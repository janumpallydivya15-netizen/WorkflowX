import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

old_load = """    const loadIncidents = async () => {
        if (showLoading) setLoading(true);
        setError(null);"""

new_load = """    const loadIncidents = async (showLoading = true) => {
        if (showLoading) setLoading(true);
        setError(null);"""

content = content.replace(old_load, new_load)

with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
    f.write(content)
print("IncidentsPage patched.")
