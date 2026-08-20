import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

new_block = """
export const DashboardService = {
    getSummary: () => fetchApi('/dashboard/summary'),
    getRecentActivity: () => fetchApi('/dashboard/recent-activity')
};
"""

if "export const DashboardService" not in content:
    content += new_block
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Successfully patched api.js")
else:
    print("DashboardService already exists in api.js")
