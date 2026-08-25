import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

old_fetch = """            try {
                const tl = await IncidentTimelineService.getTimeline(id);
                setTimeline(tl);
            } catch (err) {
                setTimeline([]);
            }"""

new_fetch = """            try {
                const tl = await IncidentTimelineService.getTimeline(id);
                setTimeline(tl.reverse());
            } catch (err) {
                setTimeline([]);
            }"""

if old_fetch in content:
    content = content.replace(old_fetch, new_fetch)
    with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
        f.write(content)
    print("Timeline sorted chronologically.")
else:
    print("Error: Target code block not found.")
