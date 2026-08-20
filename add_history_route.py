import re

with open('backend/app/routers/recovery.py', 'r') as f:
    content = f.read()

new_route = """
@router.get("/history")
def get_recovery_history(db: Session = Depends(get_db)):
    return recovery_service.get_all_recovery_history(db)
"""

if "def get_recovery_history" not in content:
    content += "\n" + new_route
    with open('backend/app/routers/recovery.py', 'w') as f:
        f.write(content)
    print("Added get_recovery_history route")
else:
    print("Route already exists")
