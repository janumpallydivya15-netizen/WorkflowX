const API_BASE = '/api';

async function fetchApi(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers,
    };
    
    const response = await fetch(url, { ...options, headers });
    
    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        if (errorData.error && errorData.error.message) {
            throw new Error(errorData.error.message);
        } else if (errorData.detail) {
            // FastAPI validation errors
            if (Array.isArray(errorData.detail)) {
                throw new Error(errorData.detail.map(e => e.msg).join(', '));
            }
            throw new Error(errorData.detail);
        }
        throw new Error(`API Error: ${response.statusText}`);
    }
    
    // 204 No Content
    if (response.status === 204) {
        return null;
    }
    
    return response.json();
}

export const WorkflowService = {
    getAll: () => fetchApi('/workflows'),
    get: (id) => fetchApi(`/workflows/${id}`),
    create: (data) => fetchApi('/workflows', { method: 'POST', body: JSON.stringify(data) }),
    update: (id, data) => fetchApi(`/workflows/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    updateStatus: (id, status) => fetchApi(`/workflows/${id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) }),
    delete: (id) => fetchApi(`/workflows/${id}`, { method: 'DELETE' }),

    // Steps
    getSteps: (workflowId) => fetchApi(`/workflows/${workflowId}/steps`),
    createStep: (workflowId, data) => fetchApi(`/workflows/${workflowId}/steps`, { method: 'POST', body: JSON.stringify(data) }),
    updateStep: (workflowId, stepId, data) => fetchApi(`/workflows/${workflowId}/steps/${stepId}`, { method: 'PUT', body: JSON.stringify(data) }),
    deleteStep: (workflowId, stepId) => fetchApi(`/workflows/${workflowId}/steps/${stepId}`, { method: 'DELETE' }),
};

export const ExecutionService = {
    getAll: () => fetchApi('/executions'),
    get: (id) => fetchApi(`/executions/${id}`),
    start: (workflowId) => fetchApi('/executions', { method: 'POST', body: JSON.stringify({ workflow_id: workflowId }) }),
    cancel: (id) => fetchApi(`/executions/${id}/cancel`, { method: 'POST' }),
};

export const IncidentService = {
    getAll: () => fetchApi('/incidents'),
    get: (id) => fetchApi(`/incidents/${id}`),
    updateStatus: (id, status) => fetchApi(`/incidents/${id}/status`, { method: 'PATCH', body: JSON.stringify({ status }) }),
};

export const RecoveryService = {
    getPlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`),
    analyzePlan: (incidentId) => fetchApi(`/recovery/plan/${incidentId}`, { method: 'POST' }),
    executePlan: (planId) => fetchApi(`/recovery/execute/${planId}`, { method: 'POST' }),
    getAttempts: (incidentId) => fetchApi(`/recovery/attempts/${incidentId}`),
    getHistory: () => fetchApi(`/recovery/history`),
};

export const DashboardService = {
    getSummary: () => fetchApi('/dashboard/summary'),
    getRecentActivity: () => fetchApi('/dashboard/recent-activity')
};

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

export const SettingsService = {
    get: () => fetchApi('/settings', { headers: { 'Cache-Control': 'no-cache', 'Pragma': 'no-cache' } }),
    update: (data) => fetchApi('/settings', { method: 'PUT', body: JSON.stringify(data) }),
    reset: () => fetchApi('/settings/reset', { method: 'POST' })
};

export const NotificationService = {
    getAll: (unreadOnly = false) => fetchApi(`/notifications?unread_only=${unreadOnly}`),
    getUnreadCount: () => fetchApi('/notifications/unread-count'),
    markAsRead: (id) => fetchApi(`/notifications/${id}/read`, { method: 'POST' }),
    markAllAsRead: () => fetchApi('/notifications/read-all', { method: 'POST' })
};

