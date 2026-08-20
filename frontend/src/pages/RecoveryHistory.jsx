import React, { useState, useEffect } from 'react';
import { RecoveryService } from '../services/api';

function RecoveryHistoryPage() {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Filters
    const [statusFilter, setStatusFilter] = useState('');
    const [strategyFilter, setStrategyFilter] = useState('');
    const [workflowFilter, setWorkflowFilter] = useState('');

    const [selectedAttempt, setSelectedAttempt] = useState(null);

    useEffect(() => {
        loadHistory();
    }, []);

    const loadHistory = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await RecoveryService.getHistory();
            setHistory(data);
        } catch (err) {
            setError('Failed to load recovery history.');
        } finally {
            setLoading(false);
        }
    };

    const handleView = (attempt) => {
        setSelectedAttempt(attempt);
    };

    const renderDetail = () => {
        if (!selectedAttempt) return null;
        const a = selectedAttempt;
        return (
            <div>
                <button onClick={() => setSelectedAttempt(null)} style={{ marginBottom: '1rem' }}>&larr; Back to History</button>
                
                <h2>Recovery Detail</h2>
                
                <h3>Agent Decision</h3>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', marginBottom: '2rem' }}>
                    <div><strong>Failure:</strong> {a.failure_type}</div>
                    <div><strong>Strategy:</strong> {a.strategy}</div>
                    <div><strong>Confidence:</strong> {(a.confidence * 100).toFixed(0)}%</div>
                    <div><strong>Why:</strong> {a.reason}</div>
                    <div><strong>Retry Allowed:</strong> {a.retry_allowed ? 'Yes' : 'No'}</div>
                    <div><strong>Recommended Delay:</strong> {a.recommended_delay_seconds || 0} seconds</div>
                    <div><strong>Human Intervention Required:</strong> {a.strategy === 'ESCALATE' || !a.retry_allowed ? 'Yes' : 'No'}</div>
                </div>

                <h3>Execution Details</h3>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px' }}>
                    <div><strong>Recovery ID:</strong> {a.id}</div>
                    <div><strong>Incident ID:</strong> {a.incident_id}</div>
                    <div><strong>Workflow:</strong> {a.workflow_name}</div>
                    <div><strong>Failed Step:</strong> {a.failed_step}</div>
                    <div><strong>Failure Type:</strong> {a.failure_type}</div>
                    <div><strong>Original Error:</strong> {a.original_error}</div>
                    <div><strong>Recovery Strategy:</strong> {a.strategy}</div>
                    <div><strong>Reason:</strong> {a.reason}</div>
                    <div><strong>Confidence:</strong> {a.confidence}</div>
                    <div><strong>Retry Allowed:</strong> {a.retry_allowed ? 'Yes' : 'No'}</div>
                    <div><strong>Current Retry Count:</strong> {a.current_retry_count}</div>
                    <div><strong>Maximum Retries:</strong> {a.max_retries}</div>
                    <div><strong>Remaining Retries:</strong> {a.remaining_retries}</div>
                    <div><strong>Attempt Number:</strong> {a.attempt_number}</div>
                    <div><strong>Recovery Status:</strong> {a.status}</div>
                    <div><strong>Started At:</strong> {new Date(a.started_at + 'Z').toLocaleString()}</div>
                    <div><strong>Completed At:</strong> {a.completed_at ? new Date(a.completed_at + 'Z').toLocaleString() : 'N/A'}</div>
                    <div><strong>Recovery Duration:</strong> {a.completed_at && a.started_at ? ((new Date(a.completed_at + 'Z') - new Date(a.started_at + 'Z')) / 1000).toFixed(1) + ' seconds' : 'N/A'}</div>
                    <div style={{ gridColumn: '1 / -1' }}><strong>Result:</strong> {a.result}</div>
                    <div style={{ gridColumn: '1 / -1' }}><strong>Error:</strong> {a.error_message || 'None'}</div>
                </div>
            </div>
        );
    };

    const renderList = () => {
        let filtered = history;
        if (statusFilter) filtered = filtered.filter(a => a.status === statusFilter);
        if (strategyFilter) filtered = filtered.filter(a => a.strategy === strategyFilter);
        if (workflowFilter) filtered = filtered.filter(a => a.workflow_name.toLowerCase().includes(workflowFilter.toLowerCase()));

        // Get unique values for filters
        const statuses = [...new Set(history.map(a => a.status))];
        const strategies = [...new Set(history.map(a => a.strategy))];

        return (
            <div>
                <h2>Recovery History</h2>
                <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                    <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                        <option value="">All Statuses</option>
                        {statuses.map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                    <select value={strategyFilter} onChange={(e) => setStrategyFilter(e.target.value)}>
                        <option value="">All Strategies</option>
                        {strategies.map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                    <input 
                        type="text" 
                        placeholder="Filter by workflow..." 
                        value={workflowFilter} 
                        onChange={(e) => setWorkflowFilter(e.target.value)}
                    />
                    <button onClick={loadHistory} disabled={loading}>Refresh</button>
                </div>

                {loading && <p>Loading...</p>}
                {error && <p style={{ color: 'red' }}>{error}</p>}
                
                {!loading && !error && filtered.length === 0 && (
                    <p>No recovery attempts found.</p>
                )}

                {!loading && !error && filtered.length > 0 && (
                    <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>ID</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Incident</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Workflow</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Strategy</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Attempt</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Status</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Result</th>
                                <th style={{ border: '1px solid #ddd', padding: '8px', textAlign: 'left' }}>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filtered.map(attempt => (
                                <tr key={attempt.id}>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.id}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.incident_id}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.workflow_name}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.strategy}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.attempt_number}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.status}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>{attempt.result}</td>
                                    <td style={{ border: '1px solid #ddd', padding: '8px' }}>
                                        <button onClick={() => handleView(attempt)}>View</button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>
        );
    };

    return (
        <div className="recovery-history-container">
            {selectedAttempt ? renderDetail() : renderList()}
        </div>
    );
}

export default RecoveryHistoryPage;
