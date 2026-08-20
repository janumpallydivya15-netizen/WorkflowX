import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

new_block = """
export const AuditService = {
    getEvents: (filters) => {
        let query = new URLSearchParams();
        if (filters?.incident_id) query.append('incident_id', filters.incident_id);
        if (filters?.workflow_id) query.append('workflow_id', filters.workflow_id);
        if (filters?.event_type) query.append('event_type', filters.event_type);
        return fetchApi(`/audit?${query.toString()}`);
    }
};

export const IncidentTimelineService = {
    getTimeline: (incidentId) => fetchApi(`/incidents/${incidentId}/timeline`)
};
"""

if "export const AuditService" not in content:
    content += new_block
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Successfully patched api.js")
else:
    print("Already patched")
