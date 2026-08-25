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
        return null;
    }

    const { workflows, executions, incidents, recovery } = summary;

    const recentIncidents = activity.filter(a => a.type === 'Incident');
    const recentRecoveries = activity.filter(a => a.type === 'Recovery');

    return (
        <div style={{ padding: '1rem' }}>
            <h2>Dashboard</h2>
            
            <h3 style={sectionHeaderStyle}>1. Workflow Metrics</h3>
            <div style={gridStyle}>
                <div style={cardStyle}>
                    <h4>Total Workflows</h4>
                    <p style={valStyle}>{workflows.total}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Active Workflows</h4>
                    <p style={valStyle}>{workflows.active}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Total Executions</h4>
                    <p style={valStyle}>{executions.total}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Successful Executions</h4>
                    <p style={valStyle}>{executions.success}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Failed Executions</h4>
                    <p style={valStyle}>{executions.failed}</p>
                </div>
            </div>

            <h3 style={sectionHeaderStyle}>2. Recovery Metrics</h3>
            <div style={gridStyle}>
                <div style={cardStyle}>
                    <h4>Recovery Attempts</h4>
                    <p style={valStyle}>{recovery.total}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Successful Recoveries</h4>
                    <p style={valStyle}>{recovery.success}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Failed Recoveries</h4>
                    <p style={valStyle}>{recovery.failed}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Recovery Success Rate</h4>
                    <p style={valStyle}>{recovery.success_rate.toFixed(1)}%</p>
                </div>
                <div style={cardStyle}>
                    <h4>Mean Time To Recovery</h4>
                    <p style={valStyle}>{incidents.mttr !== null && incidents.mttr !== undefined ? incidents.mttr.toFixed(1) + 's' : 'N/A'}</p>
                </div>
            </div>

            <h3 style={sectionHeaderStyle}>3. Incident Metrics</h3>
            <div style={gridStyle}>
                <div style={cardStyle}>
                    <h4>Total Incidents</h4>
                    <p style={valStyle}>{incidents.total}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Open Incidents</h4>
                    <p style={valStyle}>{incidents.open}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Analyzing</h4>
                    <p style={valStyle}>{incidents.analyzing}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Recovering</h4>
                    <p style={valStyle}>{incidents.recovering}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Recovered</h4>
                    <p style={valStyle}>{incidents.recovered}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Escalated</h4>
                    <p style={valStyle}>{incidents.escalated}</p>
                </div>
            </div>

            <h3 style={sectionHeaderStyle}>4. Operational Insights</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '2rem' }}>
                <div style={cardStyle}>
                    <h4>Most Common Failure Type</h4>
                    <p style={valStyle}>{incidents.most_common_failure}</p>
                </div>
                <div style={cardStyle}>
                    <h4>Most Failure-Prone Workflow</h4>
                    <p style={valStyle}>{workflows.most_failure_prone}</p>
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
                <div>
                    <h4>Recent Incidents</h4>
                    {recentIncidents.length > 0 ? (
                        <table style={tableStyle}>
                            <thead>
                                <tr>
                                    <th style={thStyle}>Workflow</th>
                                    <th style={thStyle}>Status</th>
                                    <th style={thStyle}>Timestamp</th>
                                </tr>
                            </thead>
                            <tbody>
                                {recentIncidents.map((act, idx) => (
                                    <tr key={idx}>
                                        <td style={tdStyle}>{act.workflow}</td>
                                        <td style={tdStyle}>{act.status}</td>
                                        <td style={tdStyle}>{act.timestamp ? new Date(act.timestamp + 'Z').toLocaleString() : 'N/A'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No recent incidents.</p>
                    )}
                </div>

                <div>
                    <h4>Recent Recovery Activity</h4>
                    {recentRecoveries.length > 0 ? (
                        <table style={tableStyle}>
                            <thead>
                                <tr>
                                    <th style={thStyle}>Workflow</th>
                                    <th style={thStyle}>Status</th>
                                    <th style={thStyle}>Timestamp</th>
                                </tr>
                            </thead>
                            <tbody>
                                {recentRecoveries.map((act, idx) => (
                                    <tr key={idx}>
                                        <td style={tdStyle}>{act.workflow}</td>
                                        <td style={tdStyle}>{act.status}</td>
                                        <td style={tdStyle}>{act.timestamp ? new Date(act.timestamp + 'Z').toLocaleString() : 'N/A'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No recent recovery activity.</p>
                    )}
                </div>
            </div>
        </div>
    );
}

const sectionHeaderStyle = {
    marginTop: '2rem',
    borderBottom: '1px solid #ccc',
    paddingBottom: '0.5rem',
    marginBottom: '1rem'
};

const gridStyle = {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
    gap: '1rem',
    marginBottom: '2rem'
};

const cardStyle = {
    padding: '1rem',
    border: '1px solid #ccc',
    borderRadius: '8px',
    backgroundColor: '#f9f9f9',
    textAlign: 'center',
    boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
};

const valStyle = {
    fontSize: '1.8rem',
    fontWeight: 'bold',
    margin: '0.5rem 0 0 0',
    color: '#333'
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
