import React, { useState, useEffect } from 'react';
import { DashboardService } from '../services/api';

function Dashboard() {
    const [summary, setSummary] = useState(null);
    const [activity, setActivity] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        setError(null);
        try {
            const sumData = await DashboardService.getSummary();
            const actData = await DashboardService.getRecentActivity();
            setSummary(sumData);
            setActivity(actData);
        } catch (err) {
            setError('Failed to load dashboard data.');
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return <div style={{ padding: '1rem' }}>Loading dashboard...</div>;
    }

    if (error) {
        return <div style={{ padding: '1rem', color: 'red' }}>{error}</div>;
    }

    if (!summary) {
        return null; // or empty state if summary is null
    }

    const { workflows, executions, incidents, recovery, workflow_health } = summary;

    return (
        <div style={{ padding: '1rem' }}>
            <h2>Dashboard</h2>
            
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem' }}>
                <div style={cardStyle}>
                    <h3>Total Workflows</h3>
                    <p style={valStyle}>{workflows.total}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Active Workflows</h3>
                    <p style={valStyle}>{workflows.active}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Total Executions</h3>
                    <p style={valStyle}>{executions.total}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Failed Executions</h3>
                    <p style={valStyle}>{executions.failed}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Open Incidents</h3>
                    <p style={valStyle}>{incidents.open}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Recovery Attempts</h3>
                    <p style={valStyle}>{recovery.total}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Successful Recoveries</h3>
                    <p style={valStyle}>{recovery.success}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Failed Recoveries</h3>
                    <p style={valStyle}>{recovery.failed}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Recovery Success Rate</h3>
                    <p style={valStyle}>{recovery.success_rate.toFixed(1)}%</p>
                </div>
                <div style={cardStyle}>
                    <h3>Mean Time To Recovery</h3>
                    <p style={valStyle}>{incidents.mttr !== null && incidents.mttr !== undefined ? incidents.mttr.toFixed(1) + 's' : 'N/A'}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Most Common Failure</h3>
                    <p style={valStyle}>{incidents.most_common_failure}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Most Failure-Prone Workflow</h3>
                    <p style={valStyle}>{workflows.most_failure_prone}</p>
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
                <div>
                    <h3>Execution Statistics</h3>
                    <table style={tableStyle}>
                        <tbody>
                            <tr><td style={tdStyle}>Total Executions</td><td style={tdStyle}>{executions.total}</td></tr>
                            <tr><td style={tdStyle}>SUCCESS</td><td style={tdStyle}>{executions.success}</td></tr>
                            <tr><td style={tdStyle}>FAILED</td><td style={tdStyle}>{executions.failed}</td></tr>
                        </tbody>
                    </table>
                </div>

                <div>
                    <h3>Incident Summary</h3>
                    <table style={tableStyle}>
                        <tbody>
                            <tr><td style={tdStyle}>Total Incidents</td><td style={tdStyle}>{incidents.total}</td></tr>
                            <tr><td style={tdStyle}>Open</td><td style={tdStyle}>{incidents.open}</td></tr>
                            <tr><td style={tdStyle}>Analyzing</td><td style={tdStyle}>{incidents.analyzing}</td></tr>
                            <tr><td style={tdStyle}>Recovering</td><td style={tdStyle}>{incidents.recovering}</td></tr>
                            <tr><td style={tdStyle}>Recovered</td><td style={tdStyle}>{incidents.recovered}</td></tr>
                            <tr><td style={tdStyle}>Escalated</td><td style={tdStyle}>{incidents.escalated}</td></tr>
                            <tr><td style={tdStyle}>Closed</td><td style={tdStyle}>{incidents.closed}</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
                <div>
                    <h3>Recovery Performance</h3>
                    <table style={tableStyle}>
                        <tbody>
                            <tr><td style={tdStyle}>Total Attempts</td><td style={tdStyle}>{recovery.total}</td></tr>
                            <tr><td style={tdStyle}>Successful Attempts</td><td style={tdStyle}>{recovery.success}</td></tr>
                            <tr><td style={tdStyle}>Failed Attempts</td><td style={tdStyle}>{recovery.failed}</td></tr>
                            <tr><td style={tdStyle}>Success Rate</td><td style={tdStyle}>{recovery.success_rate.toFixed(1)}%</td></tr>
                        </tbody>
                    </table>
                    
                    <h4 style={{ marginTop: '1rem' }}>Agent Decision Metrics</h4>
                    <ul style={{ listStyleType: 'none', padding: 0 }}>
                        {Object.entries(recovery.strategies).length > 0 ? (
                            Object.entries(recovery.strategies).map(([strat, count]) => (
                                <li key={strat}>{strat}: {count}</li>
                            ))
                        ) : (
                            <li>No recovery strategies used yet.</li>
                        )}
                    </ul>
                </div>

                <div>
                    <h3>Failure Types</h3>
                    <ul style={{ listStyleType: 'none', padding: 0 }}>
                        {Object.entries(incidents.failure_types).length > 0 ? (
                            Object.entries(incidents.failure_types).map(([type, count]) => (
                                <li key={type}>{type}: {count}</li>
                            ))
                        ) : (
                            <li>No incident failure types recorded yet.</li>
                        )}
                    </ul>
                </div>
            </div>

            <div style={{ marginBottom: '2rem' }}>
                <h3>Workflow Health</h3>
                {workflow_health.length > 0 ? (
                    <table style={tableStyle}>
                        <thead>
                            <tr>
                                <th style={thStyle}>Workflow Name</th>
                                <th style={thStyle}>Status</th>
                                <th style={thStyle}>Total Executions</th>
                                <th style={thStyle}>Success</th>
                                <th style={thStyle}>Failed</th>
                                <th style={thStyle}>Success Rate</th>
                                <th style={thStyle}>Open Incidents</th>
                                <th style={thStyle}>Recovered</th>
                                <th style={thStyle}>Escalated</th>
                                <th style={thStyle}>Avg Recovery Time</th>
                            </tr>
                        </thead>
                        <tbody>
                            {workflow_health.map(wh => (
                                <tr key={wh.id}>
                                    <td style={tdStyle}>{wh.name}</td>
                                    <td style={tdStyle}>{wh.status}</td>
                                    <td style={tdStyle}>{wh.total_executions}</td>
                                    <td style={tdStyle}>{wh.success_executions}</td>
                                    <td style={tdStyle}>{wh.failed_executions}</td>
                                    <td style={tdStyle}>{wh.success_rate.toFixed(1)}%</td>
                                    <td style={tdStyle}>{wh.open_incidents}</td>
                                    <td style={tdStyle}>{wh.recovered_incidents}</td>
                                    <td style={tdStyle}>{wh.escalated_incidents}</td>
                                    <td style={tdStyle}>{wh.average_recovery_time !== null && wh.average_recovery_time !== undefined ? wh.average_recovery_time.toFixed(1) + 's' : 'N/A'}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <p>No workflows exist.</p>
                )}
            </div>

            <div>
                <h3>Recent Activity</h3>
                {activity.length > 0 ? (
                    <table style={tableStyle}>
                        <thead>
                            <tr>
                                <th style={thStyle}>Type</th>
                                <th style={thStyle}>Workflow</th>
                                <th style={thStyle}>Status</th>
                                <th style={thStyle}>Timestamp</th>
                                <th style={thStyle}>Description</th>
                            </tr>
                        </thead>
                        <tbody>
                            {activity.map((act, index) => (
                                <tr key={index}>
                                    <td style={tdStyle}>{act.type}</td>
                                    <td style={tdStyle}>{act.workflow}</td>
                                    <td style={tdStyle}>{act.status}</td>
                                    <td style={tdStyle}>{act.timestamp ? new Date(act.timestamp + 'Z').toLocaleString() : 'N/A'}</td>
                                    <td style={tdStyle}>{act.description}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <p>No recent activity.</p>
                )}
            </div>
        </div>
    );
}

const cardStyle = {
    padding: '1rem',
    border: '1px solid #ccc',
    borderRadius: '8px',
    backgroundColor: '#f9f9f9',
    textAlign: 'center'
};

const valStyle = {
    fontSize: '2rem',
    fontWeight: 'bold',
    margin: '0.5rem 0 0 0'
};

const tableStyle = {
    width: '100%',
    borderCollapse: 'collapse',
    marginTop: '0.5rem'
};

const thStyle = {
    border: '1px solid #ddd',
    padding: '8px',
    textAlign: 'left',
    backgroundColor: '#f2f2f2'
};

const tdStyle = {
    border: '1px solid #ddd',
    padding: '8px'
};

export default Dashboard;
