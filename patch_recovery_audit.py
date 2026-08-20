import re

with open('backend/app/services/recovery_engine.py', 'r') as f:
    content = f.read()

if "from .audit_service import AuditService" not in content:
    content = "from .audit_service import AuditService\n" + content

# 1. FAILURE_CLASSIFIED and INCIDENT_ANALYZING
old_analyze = """            # 3. Analyze failure & Classify
            workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
            
            # Override Incident error code classification dynamically as requested by Phase 10
            # Ensure it falls into one of the 6 categories
            error_code = incident.error_code or "UNKNOWN_ERROR"
            failure_type = AutonomousRecoveryEngine._classify_error(error_code)"""

new_analyze = """            # 3. Analyze failure & Classify
            workflow = db.query(Workflow).filter(Workflow.id == incident.workflow_id).first()
            AuditService.log_event(db, "INCIDENT_ANALYZING", "Incident moved to analyzing", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
            
            # Override Incident error code classification dynamically as requested by Phase 10
            # Ensure it falls into one of the 6 categories
            error_code = incident.error_code or "UNKNOWN_ERROR"
            failure_type = AutonomousRecoveryEngine._classify_error(error_code)
            AuditService.log_event(db, "FAILURE_CLASSIFIED", f"Failure classified as {failure_type} because the external service returned {error_code}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
"""
if "FAILURE_CLASSIFIED" not in content:
    content = content.replace(old_analyze, new_analyze)

# 2. RECOVERY_STRATEGY_SELECTED
old_strategy = """            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, max_retries)
            
            # 5. Save recovery recommendation"""
new_strategy = """            strategy_data = AutonomousRecoveryEngine._select_strategy(failure_type, current_retries, max_retries)
            AuditService.log_event(db, "RECOVERY_STRATEGY_SELECTED", f"{strategy_data['strategy']} selected because {strategy_data['reason']}", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
            
            # 5. Save recovery recommendation"""
if "RECOVERY_STRATEGY_SELECTED" not in content:
    content = content.replace(old_strategy, new_strategy)

# 3. HUMAN_INTERVENTION_REQUIRED
old_escalate = """                # Create a specific recovery attempt record explaining the escalation
                attempt = RecoveryAttempt(
                    recovery_plan_id=plan.id,"""
new_escalate = """                AuditService.log_event(db, "HUMAN_INTERVENTION_REQUIRED", "Automatic recovery is not allowed. Human intervention is required.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                AuditService.log_event(db, "INCIDENT_ESCALATED", "Incident escalated", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                
                # Create a specific recovery attempt record explaining the escalation
                attempt = RecoveryAttempt(
                    recovery_plan_id=plan.id,"""
if "HUMAN_INTERVENTION_REQUIRED" not in content:
    content = content.replace(old_escalate, new_escalate)

# 4. RECOVERY_STARTED
old_exec = """            try:
                # Set status to RECOVERING manually before executing in case we want strict state checks
                incident.status = "RECOVERING"
                db.commit()"""
new_exec = """            try:
                # Set status to RECOVERING manually before executing in case we want strict state checks
                incident.status = "RECOVERING"
                db.commit()
                AuditService.log_event(db, "RECOVERY_STARTED", f"Automatic recovery started using {plan.strategy}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                AuditService.log_event(db, "RECOVERY_RETRY", f"Recovery retry attempt {current_retries + 1} started.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
"""
if "RECOVERY_STARTED" not in content:
    content = content.replace(old_exec, new_exec)

# 5. RECOVERY_SUCCEEDED / INCIDENT_RECOVERED
old_succ = """                if attempt.status == "SUCCESS":
                    # Verification succeeded!
                    # execute_recovery_plan sets incident.status = RECOVERED.
                    break"""
new_succ = """                if attempt.status == "SUCCESS":
                    AuditService.log_event(db, "RECOVERY_VERIFIED", "Recovery verification successful.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    AuditService.log_event(db, "RECOVERY_SUCCEEDED", f"Recovery succeeded after retry attempt {current_retries + 1}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    AuditService.log_event(db, "INCIDENT_RECOVERED", "Incident marked RECOVERED", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    # Verification succeeded!
                    # execute_recovery_plan sets incident.status = RECOVERED.
                    break"""
if "RECOVERY_SUCCEEDED" not in content:
    content = content.replace(old_succ, new_succ)

# 6. RECOVERY_FAILED
old_fail = """                elif attempt.status == "FAILED":
                    # Verification failed (retry failed)
                    db.refresh(incident)
                    if incident.status == "ESCALATED":
                        break"""
new_fail = """                elif attempt.status == "FAILED":
                    AuditService.log_event(db, "RECOVERY_FAILED", f"Recovery failed for retry attempt {current_retries + 1}.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                    # Verification failed (retry failed)
                    db.refresh(incident)
                    if incident.status == "ESCALATED":
                        AuditService.log_event(db, "RETRY_LIMIT_REACHED", "Maximum retries reached.", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                        AuditService.log_event(db, "INCIDENT_ESCALATED", "Incident escalated", incident_id=incident.id, workflow_id=workflow.id, execution_id=incident.execution_id)
                        break"""
if "RECOVERY_FAILED" not in content:
    content = content.replace(old_fail, new_fail)

with open('backend/app/services/recovery_engine.py', 'w') as f:
    f.write(content)
print("Successfully patched recovery_engine.py")
