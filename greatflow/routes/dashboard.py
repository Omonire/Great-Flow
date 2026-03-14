from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required, current_user
from greatflow.models import db, Instruction, CreditUsage, ActivityLog, Integration
from greatflow.ai.agent import get_agent_executor
from greatflow.utils.logger import ai_logger

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route("/dashboard")
@login_required
def index():
    instructions = Instruction.query.filter_by(user_id=current_user.id).order_by(Instruction.timestamp.desc()).limit(10).all()
    usages = CreditUsage.query.filter_by(user_id=current_user.id).order_by(CreditUsage.timestamp.desc()).limit(10).all()
    return render_template("dashboard.html", instructions=reversed(instructions), usages=usages)

@dashboard_bp.route("/execute", methods=["POST"])
@login_required
def execute():
    user_input = request.form.get("instruction")
    if not user_input:
        flash("Please enter an instruction.")
        return redirect(url_for("dashboard.index"))

    # Check credits
    if current_user.credits < 10: # Cost per AI action
        flash("Insufficient credits. Please contact admin to add more.")
        return redirect(url_for("dashboard.index"))

    # Log the instruction
    instruction_record = Instruction(user_id=current_user.id, natural_language_input=user_input)
    db.session.add(instruction_record)
    db.session.commit()

    # Get agent and execute
    integration = Integration.query.filter_by(user_id=current_user.id, service_name='google').first()
    token = integration.credentials_json if integration else session.get('google_token')

    if not token:
        flash("Google account not connected or session expired. Please log in again.")
        return redirect(url_for("auth.login"))

    try:
        agent = get_agent_executor(token)
        response = agent.run(user_input)

        instruction_record.response = response
        instruction_record.status = 'success'

        # Deduct credits
        current_user.credits -= 10
        usage = CreditUsage(user_id=current_user.id, credits_amount=-10, activity_description=f"AI Execution: {user_input[:50]}...")
        db.session.add(usage)

        # Log activity
        log = ActivityLog(user_id=current_user.id, activity_type='AI Execution', description=f"Executed: {user_input[:50]}")
        db.session.add(log)

        db.session.commit()
        ai_logger.info(f"Successfully executed instruction for user {current_user.email}")

    except Exception as e:
        ai_logger.error(f"Error executing instruction for user {current_user.email}: {str(e)}")
        instruction_record.response = f"Error: {str(e)}"
        instruction_record.status = 'failed'
        db.session.commit()
        flash("An error occurred while processing your request.")

    return redirect(url_for("dashboard.index"))
