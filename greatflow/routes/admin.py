from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from greatflow.models import db, User, ActivityLog, Instruction, CreditUsage
from greatflow.utils.logger import system_logger
from functools import wraps

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("You do not have permission to access this page.")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route("/admin")
@login_required
@admin_required
def index():
    users = User.query.all()
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(50).all()
    return render_template("admin/index.html", users=users, logs=logs)

@admin_bp.route("/admin/update_credits", methods=["POST"])
@login_required
@admin_required
def update_credits():
    user_id = request.form.get("user_id")
    amount = int(request.form.get("amount"))
    user = User.query.get(user_id)
    if user:
        user.credits += amount
        usage = CreditUsage(user_id=user.id, credits_amount=amount, activity_description=f"Admin adjustment: {amount} credits")
        db.session.add(usage)
        db.session.commit()
        system_logger.info(f"Admin {current_user.email} updated credits for {user.email} by {amount}")
        flash(f"Updated credits for {user.email}")
    return redirect(url_for("admin.index"))

@admin_bp.route("/admin/reset_db", methods=["POST"])
@login_required
@admin_required
def reset_db():
    # Only allow super admin to reset
    if current_user.email == current_app.config['SUPER_ADMIN_EMAIL']:
        db.drop_all()
        db.create_all()
        system_logger.warning(f"Database reset by {current_user.email}")
        flash("Database has been reset.")
        return redirect(url_for("auth.logout"))
    else:
        flash("Unauthorized action.")
        return redirect(url_for("admin.index"))
