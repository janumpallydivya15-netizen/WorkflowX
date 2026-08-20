import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

import_timeline = "import { IncidentTimelineService } from '../services/api';\n"
if "IncidentTimelineService" not in content:
    content = content.replace("import { IncidentService", import_timeline + "import { IncidentService")

if "const [timeline, setTimeline] = useState([]);" not in content:
    content = content.replace(
        "const [executing, setExecuting] = useState(false);",
        "const [executing, setExecuting] = useState(false);\n    const [timeline, setTimeline] = useState([]);"
    )

if "const timelineData = await IncidentTimelineService.getTimeline(id);" not in content:
    content = content.replace(
        "const attempts = await RecoveryService.getAttempts(id);\n            setRecoveryAttempts(attempts);",
        "const attempts = await RecoveryService.getAttempts(id);\n            setRecoveryAttempts(attempts);\n            const timelineData = await IncidentTimelineService.getTimeline(id);\n            setTimeline(timelineData);"
    )

# Now add Timeline UI to renderDetail()
# Calculate resolution time: (completed_at - created_at)
# Incident Timeline

old_detail_ui = """                <div style={{ marginTop: '1rem' }}>
                    <h3>Update Status</h3>"""

new_detail_ui = """                <div style={{ marginTop: '1rem' }}>
                    <h3>Incident Timeline</h3>
                    <div style={{ padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', backgroundColor: '#fafafa' }}>
                        {timeline.length > 0 ? timeline.map(event => (
                            <div key={event.id} style={{ marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '0.5rem' }}>
                                <div style={{ fontSize: '0.85rem', color: '#666' }}>
                                    {new Date(event.timestamp + 'Z').toLocaleString()} - <strong>{event.event_type}</strong>
                                </div>
                                <div>{event.message}</div>
                            </div>
                        )) : <p>No events found.</p>}
                    </div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                    <h3>Update Status</h3>"""

if "Incident Timeline" not in content:
    content = content.replace(old_detail_ui, new_detail_ui)

# Resolution Time
old_status_ui = """                        <div><strong>Status:</strong> {currentIncident.status}</div>"""
new_status_ui = """                        <div><strong>Status:</strong> {currentIncident.status}</div>
                        <div><strong>Resolution Time:</strong> {currentIncident.resolved_at ? ((new Date(currentIncident.resolved_at + 'Z') - new Date(currentIncident.created_at + 'Z')) / 1000).toFixed(1) + ' seconds' : 'Not yet resolved'}</div>"""

if "Resolution Time:" not in content:
    content = content.replace(old_status_ui, new_status_ui)

with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
    f.write(content)
print("Successfully patched IncidentsPage.jsx")
