import React, { useState, useEffect } from 'react';
import { IncidentTimelineService } from '../services/api';
import { IncidentService, WorkflowService, RecoveryService } from '../services/api';

function IncidentsPage() {
    const [incidents, setIncidents] = useState([]);
    const [view, setView] = useState('list'); // 'list' or 'detail'
    const [currentIncident, setCurrentIncident] = useState(null);
    const [recoveryPlan, setRecoveryPlan] = useState(null);
    const [analyzing, setAnalyzing] = useState(false);
    const [executing, setExecuting] = useState(false);
    const [timeline, setTimeline] = useState([]);
    const [attempts, setAttempts] = useState([]);
    const [executionResult, setExecutionResult] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Filters
    const [statusFilter, setStatusFilter] = useState('');
    const [severityFilter, setSeverityFilter] = useState('');
    const [typeFilter, setTypeFilter] = useState('');

    useEffect(() => {
        if (view === 'list') {
            loadIncidents();
        }
    }, [view]);

    useEffect(() => {
        let interval;
        if (view === 'detail' && currentIncident) {
            if (['OPEN', 'ANALYZING', 'RECOVERING'].includes(currentIncident.status)) {
                interval = setInterval(() => {
                    handleViewIncident(currentIncident.id, false);
                }, 3000);
            }
        }
        return () => {
            if (interval) clearInterval(interval);
        };
    }, [view, currentIncident?.status]);


    const loadIncidents = async (showLoading = true) => {
        if (showLoading) setLoading(true);
        setError(null);
        try {
            const data = await IncidentService.getAll();
            const workflows = await WorkflowService.getAll();
            const workflowMap = {};
            workflows.forEach(w => {
                workflowMap[w.id] = w.name;
            });
            const enrichedData = data.map(inc => ({
                ...inc,
                workflow_name: workflowMap[inc.workflow_id] || inc.workflow_id
            }));
            setIncidents(enrichedData);
        } catch (err) {
            setError(err.message || 'Failed to load incidents.');
        } finally {
            setLoading(false);
        }
    };

    const handleViewIncident = async (id, showLoading = true) => {
        if (showLoading) setLoading(true);
        setError(null);
        try {
            const data = await IncidentService.get(id);
            // Fetch workflow to show criticality and names
            const wfData = await WorkflowService.get(data.workflow_id);
            
            // Execution context processing
            let prevStep = 'None';
            let nextStep = 'None';
            let stepOrder = 'Unknown';
            let totalEnabled = 0;
            let completedSteps = 0;

            try {
                const stepsData = await WorkflowService.getSteps(data.workflow_id);
                const enabledSteps = stepsData.filter(s => s.is_enabled).sort((a, b) => a.step_order - b.step_order);
                totalEnabled = enabledSteps.length;
                
                const failedIndex = enabledSteps.findIndex(s => s.name === data.failed_step);
                
                if (failedIndex !== -1) {
                    stepOrder = enabledSteps[failedIndex].step_order;
                    completedSteps = failedIndex; // All prior enabled steps completed
                    if (failedIndex > 0) {
                        prevStep = enabledSteps[failedIndex - 1].name;
                    }
                    if (failedIndex < enabledSteps.length - 1) {
                        nextStep = enabledSteps[failedIndex + 1].name;
                    }
                }
            } catch (stepErr) {
                console.error("Failed to fetch execution context", stepErr);
            }

            try {
                const plan = await RecoveryService.getPlan(id);
                setRecoveryPlan(plan);
            } catch (planErr) {
                setRecoveryPlan(null);
            }

            setCurrentIncident({ 
                ...data, 
                workflow_name: wfData.name, 
                workflow_criticality: wfData.criticality, 
                max_retries: wfData.max_retries,
                context: { prevStep, nextStep, stepOrder, totalEnabled, completedSteps }
            });
            
            try {
                const atts = await RecoveryService.getAttempts(id);
                setAttempts(atts);
            } catch (err) {
                setAttempts([]);
            }

            try {
                const tl = await IncidentTimelineService.getTimeline(id);
                setTimeline(tl.reverse());
            } catch (err) {
                setTimeline([]);
            }

            setView('detail');
        } catch (err) {
            setError(err.message || 'Failed to load incident detail.');
        } finally {
            setLoading(false);
        }
    };

    const handleAnalyzeRecovery = async () => {
        setAnalyzing(true);
        setError(null);
        try {
            const plan = await RecoveryService.analyzePlan(currentIncident.id);
            setRecoveryPlan(plan);
        } catch (err) {
            setError(err.message || 'Unable to generate recovery plan. Please try again.');
        } finally {
            setAnalyzing(false);
        }
    };

    
    const handleExecuteRecovery = async () => {
        if (!window.confirm(`Are you sure you want to execute this recovery plan?\n\nStrategy: ${recoveryPlan.strategy}\nIncident: ${currentIncident.id}\nFailed Step: ${currentIncident.failed_step}\nRemaining Retries: ${recoveryPlan.remaining_retries}`)) return;

        setExecuting(true);
        setError(null);
        setExecutionResult('');
        try {
            await RecoveryService.executePlan(recoveryPlan.id);
            setExecutionResult('Recovery executed successfully.');
            handleViewIncident(currentIncident.id); // Reload data
        } catch (err) {
            setExecutionResult('Recovery execution failed.');
            setError(err.message || 'Recovery execution failed.');
            handleViewIncident(currentIncident.id); // Reload to see latest attempts
        } finally {
            setExecuting(false);
        }
    };

    const handleUpdateStatus = async (status) => {
        try {
            await IncidentService.updateStatus(currentIncident.id, status);
            handleViewIncident(currentIncident.id); // reload
        } catch (err) {
            setError(err.message || 'Failed to update status.');
        }
    };

    const renderList = () => {
        let filtered = incidents;
        if (statusFilter) filtered = filtered.filter(i => i.status === statusFilter);
        if (severityFilter) filtered = filtered.filter(i => i.severity === severityFilter);
        if (typeFilter) filtered = filtered.filter(i => i.failure_type === typeFilter);

        return (
            <div>
                <h2>Incidents</h2>
                
                <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                    <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
                        <option value="">All Statuses</option>
                        <option value="OPEN">OPEN</option>
                        <option value="ANALYZING">ANALYZING</option>
                        <option value="RECOVERING">RECOVERING</option>
                        <option value="RECOVERED">RECOVERED</option>
                        <option value="ESCALATED">ESCALATED</option>
                        <option value="CLOSED">CLOSED</option>
                    </select>
                    <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value)}>
                        <option value="">All Severities</option>
                        <option value="LOW">LOW</option>
                        <option value="MEDIUM">MEDIUM</option>
                        <option value="HIGH">HIGH</option>
                        <option value="CRITICAL">CRITICAL</option>
                    </select>
                    <select value={typeFilter} onChange={e => setTypeFilter(e.target.value)}>
                        <option value="">All Failure Types</option>
                        <option value="API_FAILURE">API_FAILURE</option>
                        <option value="TIMEOUT">TIMEOUT</option>
                        <option value="DATABASE_FAILURE">DATABASE_FAILURE</option>
                        <option value="VALIDATION_FAILURE">VALIDATION_FAILURE</option>
                        <option value="AUTHENTICATION_FAILURE">AUTHENTICATION_FAILURE</option>
                        <option value="CONFIGURATION_FAILURE">CONFIGURATION_FAILURE</option>
                        <option value="UNKNOWN_FAILURE">UNKNOWN_FAILURE</option>
                    </select>
                </div>

                {loading ? <p>Loading...</p> : 
                    filtered.length > 0 ? (
                        <table className="data-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Workflow</th>
                                    <th>Failed Step</th>
                                    <th>Failure Type</th>
                                    <th>Severity</th>
                                    <th>Status</th>
                                    <th>Created</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {filtered.map(inc => (
                                    <tr key={inc.id}>
                                        <td>{inc.id}</td>
                                        <td>{inc.workflow_name || inc.workflow_id}</td>
                                        <td>{inc.failed_step}</td>
                                        <td>{inc.failure_type}</td>
                                        <td>{inc.severity}</td>
                                        <td>{inc.status}</td>
                                        <td>{new Date(inc.created_at).toLocaleString()}</td>
                                        <td>
                                            <button onClick={() => handleViewIncident(inc.id)}>View</button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No incidents found.</p>
                    )
                }
            </div>
        );
    };

    const renderDetail = () => {
        if (!currentIncident) return null;
        return (
            <div>
                <button onClick={() => setView('list')} style={{ marginBottom: '1rem' }}>&larr; Back to Incidents</button>
                <h2>Incident Detail</h2>
                
                <div style={{ padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                    <div><strong>Incident ID:</strong> {currentIncident.id}</div>
                    <div><strong>Status:</strong> {currentIncident.status}</div>
                    <div><strong>Severity:</strong> {currentIncident.severity}</div>
                    <div><strong>Failure Type:</strong> {currentIncident.failure_type}</div>
                    <div><strong>Created At:</strong> {new Date(currentIncident.created_at).toLocaleString()}</div>
                    
                    <div><strong>Workflow:</strong> {currentIncident.workflow_name || currentIncident.workflow_id}</div>
                    <div><strong>Workflow Criticality:</strong> {currentIncident.workflow_criticality}</div>
                    <div><strong>Max Retries:</strong> {currentIncident.max_retries}</div>
                    
                    <div><strong>Execution ID:</strong> {currentIncident.execution_id}</div>
                    <div><strong>Execution Status:</strong> FAILED</div>
                    <div><strong>Failed Step:</strong> {currentIncident.failed_step}</div>
                    
                    <div style={{ gridColumn: 'span 2' }}>
                        <strong>Error Code:</strong> {currentIncident.error_code}
                    </div>
                    <div style={{ gridColumn: 'span 2' }}>
                        <strong>Error Message:</strong> <pre style={{ display: 'inline' }}>{currentIncident.error_message}</pre>
                    </div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                    <h3>Execution Context</h3>
                    <div style={{ padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                        <div><strong>Previous Step:</strong> {currentIncident.context?.prevStep}</div>
                        <div><strong>Failed Step:</strong> {currentIncident.failed_step}</div>
                        <div><strong>Next Step:</strong> {currentIncident.context?.nextStep}</div>
                        <div><strong>Step Order:</strong> {currentIncident.context?.stepOrder}</div>
                        <div><strong>Total Enabled Steps:</strong> {currentIncident.context?.totalEnabled}</div>
                        <div><strong>Completed Steps:</strong> {currentIncident.context?.completedSteps}</div>
                    </div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                    <h3>Recovery Recommendation</h3>
                    <div style={{ padding: '1rem', border: '1px solid #ccc', borderRadius: '4px' }}>
                        {!recoveryPlan ? (
                            <div>
                                <p style={{ marginBottom: '1rem' }}>No recovery plan generated.</p>
                                <button onClick={handleAnalyzeRecovery} disabled={analyzing}>
                                    {analyzing ? 'Analyzing...' : 'Analyze Recovery'}
                                </button>
                            </div>
                        ) : (
                            <div>
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
                                    <div><strong>Strategy:</strong> {recoveryPlan.strategy}</div>
                                    <div style={{ gridColumn: 'span 2' }}><strong>Reason:</strong> {recoveryPlan.reason}</div>
                                    <div><strong>Confidence:</strong> {recoveryPlan.confidence * 100}%</div>
                                    <div><strong>Retry Allowed:</strong> {recoveryPlan.retry_allowed ? 'Yes' : 'No'}</div>
                                    <div><strong>Current Retry Count:</strong> {recoveryPlan.current_retry_count}</div>
                                    <div><strong>Maximum Retries:</strong> {recoveryPlan.max_retries}</div>
                                    <div><strong>Remaining Retries:</strong> {recoveryPlan.remaining_retries}</div>
                                    <div><strong>Recommended Delay:</strong> {recoveryPlan.recommended_delay_seconds} seconds</div>
                                    <div><strong>Human Intervention Required:</strong> {recoveryPlan.human_intervention_required ? 'Yes' : 'No'}</div>
                                    <div><strong>Plan Status:</strong> {recoveryPlan.status}</div>
                                </div>
                                {recoveryPlan.status === 'PROPOSED' && 
                                 recoveryPlan.retry_allowed && 
                                 recoveryPlan.remaining_retries > 0 && 
                                 currentIncident.status !== 'RECOVERED' && 
                                 currentIncident.status !== 'CLOSED' && 
                                 currentIncident.status !== 'RECOVERING' && (
                                    <div style={{ marginTop: '1rem', padding: '1rem', borderTop: '1px solid #ccc' }}>
                                        <button onClick={handleExecuteRecovery} disabled={executing}>
                                            {executing ? 'Executing Recovery...' : 'Execute Recovery'}
                                        </button>
                                        {executionResult && <span style={{ marginLeft: '1rem', fontWeight: 'bold' }}>{executionResult}</span>}
                                    </div>
                                )}
                                <div style={{ marginTop: '1rem' }}>
                                    <button onClick={handleAnalyzeRecovery} disabled={analyzing || executing}>
                                        {analyzing ? 'Analyzing...' : 'Re-Analyze Recovery'}
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                    <h3>Recovery Attempts</h3>
                    {attempts.length > 0 ? (
                        <table className="data-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Strategy</th>
                                    <th>Attempt #</th>
                                    <th>Status</th>
                                    <th>Started</th>
                                    <th>Completed</th>
                                    <th>Result</th>
                                    <th>Error</th>
                                </tr>
                            </thead>
                            <tbody>
                                {attempts.map(att => (
                                    <tr key={att.id}>
                                        <td>{att.id}</td>
                                        <td>{att.strategy}</td>
                                        <td>Attempt {att.attempt_number}</td>
                                        <td>{att.status}</td>
                                        <td>{new Date(att.started_at).toLocaleString()}</td>
                                        <td>{att.completed_at ? new Date(att.completed_at).toLocaleString() : 'N/A'}</td>
                                        <td>{att.result}</td>
                                        <td>{att.error_message || '-'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No recovery attempts yet.</p>
                    )}
                </div>
                
                <div style={{ marginTop: '1rem' }}>
                    <h3>Incident Timeline</h3>
                    <div style={{ padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', backgroundColor: '#fafafa' }}>
                        {timeline.length > 0 ? timeline.map(event => (
                            <div key={event.id} style={{ marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '0.5rem' }}>
                                <div style={{ fontSize: '0.85rem', color: '#666' }}>
                                    {new Date(event.timestamp + 'Z').toLocaleString()} - <strong>{event.event_type}</strong>
                                </div>
                                <div>{event.message}</div>
                            </div>
                        )) : <p>No events found.</p>}
                    </div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                    <h3>Update Status</h3>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                        {['OPEN', 'ANALYZING', 'RECOVERING', 'RECOVERED', 'ESCALATED', 'CLOSED'].map(status => (
                            <button 
                                key={status} 
                                disabled={currentIncident.status === status}
                                onClick={() => handleUpdateStatus(status)}
                            >
                                Set {status}
                            </button>
                        ))}
                    </div>
                </div>
            </div>
        );
    };

    return (
        <div style={{ padding: '1rem' }}>
            {error && <div style={{ color: 'red', marginBottom: '1rem' }}>{error}</div>}
            {view === 'list' && renderList()}
            {view === 'detail' && renderDetail()}
        </div>
    );
}

export default IncidentsPage;
