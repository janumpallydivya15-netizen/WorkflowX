import re

with open('backend/app/routers/executions.py', 'r') as f:
    content = f.read()

new_imports = """from fastapi import APIRouter, Depends, status, BackgroundTasks
"""
if "BackgroundTasks" not in content:
    content = content.replace("from fastapi import APIRouter, Depends, status\n", new_imports)

old_func = """@router.post("", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
def start_execution(execution_in: ExecutionCreate, db: Session = Depends(get_db)):
    return ExecutionService.execute_workflow(db, execution_in.workflow_id)"""

new_func = """
def trigger_autonomous_recovery(execution_id: int):
    from ..database import SessionLocal
    from ..services.recovery_engine import AutonomousRecoveryEngine
    db = SessionLocal()
    try:
        AutonomousRecoveryEngine.process_failure_async(db, execution_id)
    finally:
        db.close()

@router.post("", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
def start_execution(execution_in: ExecutionCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    execution = ExecutionService.execute_workflow(db, execution_in.workflow_id)
    if execution.status == "FAILED":
        background_tasks.add_task(trigger_autonomous_recovery, execution.id)
    return execution
"""

if "background_tasks: BackgroundTasks" not in content:
    content = content.replace(old_func, new_func.strip())
    with open('backend/app/routers/executions.py', 'w') as f:
        f.write(content)
    print("Successfully patched executions router")
else:
    print("Already patched")
