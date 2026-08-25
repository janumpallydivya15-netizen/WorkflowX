import React, { useState, useEffect } from 'react';
import { NotificationService } from '../services/api';

function NotificationsPage() {
    const [notifications, setNotifications] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [filter, setFilter] = useState('ALL'); // ALL, UNREAD, READ, RECOVERY_SUCCESS, RECOVERY_FAILED, ESCALATED, HUMAN_INTERVENTION_REQUIRED

    useEffect(() => {
        loadNotifications();
    }, []);

    const loadNotifications = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await NotificationService.getAll(false);
            setNotifications(data);
        } catch (err) {
            setError(err.message || 'Failed to load notifications.');
        } finally {
            setLoading(false);
        }
    };

    const handleMarkAsRead = async (id) => {
        try {
            await NotificationService.markAsRead(id);
            setNotifications(notifications.map(n => n.id === id ? { ...n, is_read: true } : n));
        } catch (err) {
            setError(err.message || 'Failed to mark as read.');
        }
    };

    const handleMarkAllAsRead = async () => {
        try {
            await NotificationService.markAllAsRead();
            setNotifications(notifications.map(n => ({ ...n, is_read: true })));
        } catch (err) {
            setError(err.message || 'Failed to mark all as read.');
        }
    };

    const filteredNotifications = notifications.filter(n => {
        if (filter === 'ALL') return true;
        if (filter === 'UNREAD') return !n.is_read;
        if (filter === 'READ') return n.is_read;
        if (filter === 'RECOVERY_SUCCESS') return n.event_type === 'RECOVERY_SUCCESS';
        if (filter === 'RECOVERY_FAILED') return n.event_type === 'RECOVERY_FAILED';
        if (filter === 'ESCALATED') return n.event_type === 'INCIDENT_ESCALATED';
        if (filter === 'HUMAN_INTERVENTION_REQUIRED') return n.event_type === 'HUMAN_INTERVENTION_REQUIRED';
        return true;
    });

    return (
        <div style={{ padding: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h2>Notifications</h2>
                <button onClick={handleMarkAllAsRead} style={{ padding: '0.5rem 1rem', cursor: 'pointer' }}>Mark All as Read</button>
            </div>
            
            <div style={{ margin: '1rem 0', display: 'flex', gap: '1rem' }}>
                <select value={filter} onChange={e => setFilter(e.target.value)} style={{ padding: '0.5rem' }}>
                    <option value="ALL">All Notifications</option>
                    <option value="UNREAD">Unread</option>
                    <option value="READ">Read</option>
                    <option value="RECOVERY_SUCCESS">Recovery Success</option>
                    <option value="RECOVERY_FAILED">Recovery Failed</option>
                    <option value="ESCALATED">Escalated</option>
                    <option value="HUMAN_INTERVENTION_REQUIRED">Human Intervention Required</option>
                </select>
                <button onClick={loadNotifications} style={{ padding: '0.5rem 1rem', cursor: 'pointer' }}>Refresh</button>
            </div>

            {error && <div style={{ color: 'red', marginBottom: '1rem' }}>{error}</div>}

            {loading ? (
                <p>Loading notifications...</p>
            ) : filteredNotifications.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    {filteredNotifications.map(n => (
                        <div key={n.id} style={{
                            padding: '1rem',
                            border: '1px solid #ccc',
                            borderRadius: '4px',
                            backgroundColor: n.is_read ? '#f9f9f9' : '#e6f7ff',
                            borderLeft: n.is_read ? '4px solid #ccc' : `4px solid ${n.severity === 'HIGH' ? '#ff4d4f' : '#1890ff'}`
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                <div>
                                    <strong>{n.event_type}</strong> | Incident #{n.incident_id} | {n.workflow_name}
                                </div>
                                <div style={{ fontSize: '0.85rem', color: '#666' }}>
                                    {new Date(n.timestamp + 'Z').toLocaleString()}
                                </div>
                            </div>
                            <div style={{ marginBottom: '0.5rem' }}>
                                {n.message}
                            </div>
                            {!n.is_read && (
                                <button onClick={() => handleMarkAsRead(n.id)} style={{ padding: '0.2rem 0.5rem', fontSize: '0.8rem', cursor: 'pointer' }}>Mark as Read</button>
                            )}
                        </div>
                    ))}
                </div>
            ) : (
                <p>No notifications found.</p>
            )}
        </div>
    );
}

export default NotificationsPage;
