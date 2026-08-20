import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

old_settings = """export const SettingsService = {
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
};"""

new_settings = """export const SettingsService = {
    get: () => fetchApi('/settings'),
    update: (data) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
    reset: () => fetchApi('/settings/reset', { method: 'POST' })
};"""

if "API_BASE_URL" in content:
    content = content.replace(old_settings, new_settings)
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Patched api.js")
else:
    print("Already patched")
