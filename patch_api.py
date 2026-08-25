import re

with open('frontend/src/services/api.js', 'r') as f:
    content = f.read()

new_service = """export const NotificationService = {
    getAll: (unreadOnly = false) => fetchApi(`/notifications?unread_only=${unreadOnly}`),
    getUnreadCount: () => fetchApi('/notifications/unread-count'),
    markAsRead: (id) => fetchApi(`/notifications/${id}/read`, { method: 'POST' }),
    markAllAsRead: () => fetchApi('/notifications/read-all', { method: 'POST' })
};

"""

if "export const NotificationService" not in content:
    content += "\n" + new_service
    with open('frontend/src/services/api.js', 'w') as f:
        f.write(content)
    print("Added NotificationService")
