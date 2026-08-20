import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

settings_api = """
export const SettingsService = {
    get: async () => {
        const response = await fetch(`${API_BASE_URL}/settings`);
        if (!response.ok) throw new Error('Failed to fetch settings');
        return response.json();
    },
    update: async (data) => {
        const response = await fetch(`${API_BASE_URL}/settings`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Failed to update settings');
        }
        return response.json();
    },
    reset: async () => {
        const response = await fetch(`${API_BASE_URL}/settings/reset`, { method: 'POST' });
        if (!response.ok) throw new Error('Failed to reset settings');
        return response.json();
    }
};
"""

if "SettingsService = {" not in content:
    content += settings_api
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Added SettingsService to api.js")
else:
    print("Already added")
