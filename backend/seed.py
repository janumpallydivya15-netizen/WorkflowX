import os
import sys

# Add the parent directory to sys.path so we can import 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, init_db
from app.models import Workflow, WorkflowStep

def seed_db():
    print("Initializing database...")
    init_db()
    
    db = SessionLocal()
    try:
        # Check if we already have the seed workflow
        existing_workflow = db.query(Workflow).filter(Workflow.name == "Sample Recovery Workflow").first()
        if existing_workflow:
            print("Seed data already exists. Skipping.")
            return

        print("Creating seed data...")
        workflow = Workflow(
            name="Sample Recovery Workflow",
            description="A sample workflow to demonstrate the database structure.",
            status="ACTIVE",
            criticality="HIGH",
            max_retries=3
        )
        db.add(workflow)
        db.commit()
        db.refresh(workflow)

        step1 = WorkflowStep(
            workflow_id=workflow.id,
            name="Extract Logs",
            step_order=1,
            step_type="EXTRACTION",
            configuration={"log_level": "ERROR", "source": "server_a"}
        )
        
        step2 = WorkflowStep(
            workflow_id=workflow.id,
            name="Analyze Error",
            step_order=2,
            step_type="ANALYSIS",
            configuration={"model": "gpt-4"}
        )

        db.add_all([step1, step2])
        db.commit()
        print("Seed data created successfully.")

    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
