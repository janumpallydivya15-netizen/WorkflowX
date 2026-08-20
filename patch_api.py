import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

old_block = """export const RecoveryService = {
    getPlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`),
    analyzePlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`, { method: 'POST' }),
    executePlan: (planId) => fetchApi(`/recovery/execute/${planId}`, { method: 'POST' }),
    getAttempts: (incidentId) => fetchApi(`/recovery/attempts/${incidentId}`),
};"""

new_block = """export const RecoveryService = {
    getPlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`),
    analyzePlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`, { method: 'POST' }),
    executePlan: (planId) => fetchApi(`/recovery/execute/${planId}`, { method: 'POST' }),
    getAttempts: (incidentId) => fetchApi(`/recovery/attempts/${incidentId}`),
    getHistory: () => fetchApi(`/recovery/history`),
};"""

if old_block in content:
    content = content.replace(old_block, new_block)
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Successfully patched api.js")
else:
    print("Failed to patch api.js")
