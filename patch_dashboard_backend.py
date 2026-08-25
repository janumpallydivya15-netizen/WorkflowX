import re

with open('backend/app/services/dashboard_service.py', 'r') as f:
    content = f.read()

old_incident_logic = """    # Incident Failure Types
    failure_types = db.query(Incident.error_code, func.count(Incident.id)).group_by(Incident.error_code).all()
    failure_type_breakdown = {code: count for code, count in failure_types}
    most_common_failure = "N/A"
    if failure_type_breakdown:
        most_common_failure = max(failure_type_breakdown.items(), key=lambda x: x[1])[0]"""

new_incident_logic = """    # Incident Failure Types (proper classification)
    from .incident_service import IncidentService
    all_incidents_for_type = db.query(Incident).all()
    failure_type_breakdown = {}
    for inc in all_incidents_for_type:
        ft = IncidentService._classify_failure(inc.error_code)
        failure_type_breakdown[ft] = failure_type_breakdown.get(ft, 0) + 1
        
    most_common_failure = "N/A"
    if failure_type_breakdown:
        most_common_failure = max(failure_type_breakdown.items(), key=lambda x: x[1])[0]"""

content = content.replace(old_incident_logic, new_incident_logic)

with open('backend/app/services/dashboard_service.py', 'w') as f:
    f.write(content)
print("Updated backend dashboard service failure types.")
