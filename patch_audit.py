import re

with open('backend/app/services/audit_service.py', 'r') as f:
    content = f.read()

old_log = """        db.add(event)
        db.commit()
        db.refresh(event)
        return event"""

new_log = """        db.add(event)
        db.commit()
        db.refresh(event)
        
        # Fire non-blocking notification check
        try:
            from .notification_service import NotificationService
            NotificationService.check_and_create_notification(db, event)
        except Exception:
            pass
            
        return event"""

content = content.replace(old_log, new_log)
with open('backend/app/services/audit_service.py', 'w') as f:
    f.write(content)
print("Updated audit_service.py")
