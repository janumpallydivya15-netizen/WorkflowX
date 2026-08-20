import React, { useState, useEffect } from 'react';
import { AuditService } from '../services/api';

function AuditLogsPage() {
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Filters
    const [typeFilter, setTypeFilter] = useState('');
    const [workflowFilter, setWorkflowFilter] = useState('');
    const [incidentFilter, setIncidentFilter] = useState('');

    useEffect(() => {
        loadEvents();
    }, [typeFilter, workflowFilter, incidentFilter]);

    const loadEvents = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await AuditService.getEvents({
                event_type: typeFilter || undefined,
                workflow_id: workflowFilter || undefined,
                incident_id: incidentFilter || undefined
            });
            setEvents(data);
        } catch (err) {
            setError('Failed to load audit events.');
        } finally {
            setLoading(false);
        }
    };

    const renderList = () => {
        return (
            <div>
                <h2>Audit Logs</h2>
                <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                    <input 
                        type="text" 
                        placeholder="Event Type..." 
                        value={typeFilter} 
                        onChange={(e) => setTypeFilter(e.target.value)}
                    />
                    <input 
                        type="number" 
                        placeholder="Workflow ID..." 
                        value={workflowFilter} 
                        onChange={(e) => setWorkflowFilter(e.target.value)}
                    />
                    <input 
                        type="number" 
                        placeholder="Incident ID..." 
                        value={incidentFilter} 
                        onChange={(e) => setIncidentFilter(e.target.value)}
                    />
                    <button onClick={loadEvents} disabled={loading}>Refresh</button>
                </div>

                {loading && <p>Loading...</p>}
                {error && <p style={{ color: 'red' }}>{error}</p>}
                
                {!loading && !error && events.length === 0 && (
                    <p>No audit events found.</p>
                )}

                {!loading && !error && events.length > 0 && (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Event ID</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Timestamp</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Event Type</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Workflow ID</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Incident ID</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Message</th>
                            </tr>
                        </thead>
                        <tbody>
                            {events.map(event => (
                                <tr key={event.id}>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{event.id}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{new Date(event.timestamp + 'Z').toLocaleString()}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{event.event_type}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{event.workflow_id || '-'}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{event.incident_id || '-'}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{event.message}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>
        );
    };

    return (
        <div style={{ padding: '1rem' }}>
            {renderList()}
        </div>
    );
}

export default AuditLogsPage;
