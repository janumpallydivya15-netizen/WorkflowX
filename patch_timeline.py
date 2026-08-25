import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

old_fetch = """            try {
                const atts = await RecoveryService.getAttempts(id);
                setAttempts(atts);
            } catch (err) {
                setAttempts([]);
            }

            setView('detail');"""

new_fetch = """            try {
                const atts = await RecoveryService.getAttempts(id);
                setAttempts(atts);
            } catch (err) {
                setAttempts([]);
            }

            try {
                const tl = await IncidentTimelineService.getTimeline(id);
                setTimeline(tl);
            } catch (err) {
                setTimeline([]);
            }

            setView('detail');"""

if old_fetch in content:
    content = content.replace(old_fetch, new_fetch)
    with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
        f.write(content)
    print("Patch applied successfully.")
else:
    print("Error: Target code block not found.")
