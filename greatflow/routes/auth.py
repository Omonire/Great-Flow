from flask import Blueprint, redirect, url_for, request, session, current_app, flash
from flask_login import login_user, logout_user, login_required, current_user
import requests
import json
import secrets
from oauthlib.oauth2 import WebApplicationClient
from greatflow.models import db, User, ActivityLog, Integration
from greatflow.utils.logger import auth_logger

auth_bp = Blueprint('auth', __name__)

def get_google_provider_cfg():
    return requests.get(current_app.config['GOOGLE_DISCOVERY_URL']).json()

@auth_bp.route("/login")
def login():
    client = WebApplicationClient(current_app.config['GOOGLE_CLIENT_ID'])
    google_provider_cfg = get_google_provider_cfg()
    authorization_endpoint = google_provider_cfg["authorization_endpoint"]

    # CSRF protection for OAuth
    state = secrets.token_urlsafe(16)
    session['oauth_state'] = state

    request_uri = client.prepare_request_uri(
        authorization_endpoint,
        redirect_uri=request.base_url + "/callback",
        scope=["openid", "email", "profile", "https://www.googleapis.com/auth/gmail.modify", "https://www.googleapis.com/auth/calendar", "https://www.googleapis.com/auth/spreadsheets"],
        state=state
    )
    return redirect(request_uri)

@auth_bp.route("/login/callback")
def callback():
    # Verify state
    if request.args.get("state") != session.get('oauth_state'):
        return "Invalid state parameter", 400

    code = request.args.get("code")
    google_provider_cfg = get_google_provider_cfg()
    token_endpoint = google_provider_cfg["token_endpoint"]

    client = WebApplicationClient(current_app.config['GOOGLE_CLIENT_ID'])
    token_url, headers, body = client.prepare_token_request(
        token_endpoint,
        authorization_response=request.url,
        redirect_url=request.base_url,
        code=code
    )
    token_response = requests.post(
        token_url,
        headers=headers,
        data=body,
        auth=(current_app.config['GOOGLE_CLIENT_ID'], current_app.config['GOOGLE_CLIENT_SECRET']),
    )

    client.parse_request_body_response(json.dumps(token_response.json()))

    userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
    uri, headers, body = client.add_token(userinfo_endpoint)
    userinfo_response = requests.get(uri, headers=headers, data=body)

    if userinfo_response.json().get("email_verified"):
        unique_id = userinfo_response.json()["sub"]
        users_email = userinfo_response.json()["email"]
        users_name = userinfo_response.json()["given_name"]
    else:
        return "User email not available or not verified by Google.", 400

    user = User.query.filter_by(google_id=unique_id).first()
    if not user:
        user = User(google_id=unique_id, name=users_name, email=users_email)
        if users_email == current_app.config['SUPER_ADMIN_EMAIL']:
            user.is_admin = True
        db.session.add(user)
        db.session.commit()
        auth_logger.info(f"New user created: {users_email}")

    login_user(user)

    log = ActivityLog(user_id=user.id, activity_type='Login', description='User logged in via Google OAuth')
    db.session.add(log)
    db.session.commit()

    auth_logger.info(f"User logged in: {users_email}")

    # Store token in database
    token_json = token_response.json()
    session['google_token'] = token_json

    integration = Integration.query.filter_by(user_id=user.id, service_name='google').first()
    if not integration:
        integration = Integration(user_id=user.id, service_name='google')
        db.session.add(integration)

    integration.credentials_json = token_json
    db.session.commit()

    return redirect(url_for("dashboard.index"))

@auth_bp.route("/logout")
@login_required
def logout():
    auth_logger.info(f"User logged out: {current_user.email}")
    logout_user()
    session.clear()
    return redirect(url_for("index"))
