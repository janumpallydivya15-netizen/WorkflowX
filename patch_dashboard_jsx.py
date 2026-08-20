import re

with open('frontend/src/pages/Dashboard.jsx', 'r') as f:
    content = f.read()

# In the return grid, we want to add MTTR, Most Common Failure, etc.

# We'll replace the existing Recovery Success Rate block to insert MTTR next to it
old_grid = """                <div style={cardStyle}>
                    <h3>Recovery Success Rate</h3>
                    <p style={valStyle}>{recovery.success_rate.toFixed(1)}%</p>
                </div>
            </div>"""
new_grid = """                <div style={cardStyle}>
                    <h3>Recovery Success Rate</h3>
                    <p style={valStyle}>{recovery.success_rate.toFixed(1)}%</p>
                </div>
                <div style={cardStyle}>
                    <h3>Mean Time To Recovery</h3>
                    <p style={valStyle}>{incidents.mttr > 0 ? incidents.mttr.toFixed(1) + 's' : 'N/A'}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Most Common Failure</h3>
                    <p style={valStyle}>{incidents.most_common_failure}</p>
                </div>
                <div style={cardStyle}>
                    <h3>Most Failure-Prone Workflow</h3>
                    <p style={valStyle}>{workflows.most_failure_prone}</p>
                </div>
            </div>"""

if "Mean Time To Recovery" not in content:
    content = content.replace(old_grid, new_grid)

old_table_headers = """                            <tr>
                                <th style={thStyle}>Workflow Name</th>
                                <th style={thStyle}>Status</th>
                                <th style={thStyle}>Criticality</th>
                                <th style={thStyle}>Total Executions</th>
                                <th style={thStyle}>Success</th>
                                <th style={thStyle}>Failed</th>
                                <th style={thStyle}>Open Incidents</th>
                            </tr>"""

new_table_headers = """                            <tr>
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
                            </tr>"""

if "Avg Recovery Time" not in content:
    content = content.replace(old_table_headers, new_table_headers)

old_table_body = """                                    <td style={tdStyle}>{wh.name}</td>
                                    <td style={tdStyle}>{wh.status}</td>
                                    <td style={tdStyle}>{wh.criticality}</td>
                                    <td style={tdStyle}>{wh.total_executions}</td>
                                    <td style={tdStyle}>{wh.success_executions}</td>
                                    <td style={tdStyle}>{wh.failed_executions}</td>
                                    <td style={tdStyle}>{wh.open_incidents}</td>"""

new_table_body = """                                    <td style={tdStyle}>{wh.name}</td>
                                    <td style={tdStyle}>{wh.status}</td>
                                    <td style={tdStyle}>{wh.total_executions}</td>
                                    <td style={tdStyle}>{wh.success_executions}</td>
                                    <td style={tdStyle}>{wh.failed_executions}</td>
                                    <td style={tdStyle}>{wh.success_rate.toFixed(1)}%</td>
                                    <td style={tdStyle}>{wh.open_incidents}</td>
                                    <td style={tdStyle}>{wh.recovered_incidents}</td>
                                    <td style={tdStyle}>{wh.escalated_incidents}</td>
                                    <td style={tdStyle}>{wh.average_recovery_time > 0 ? wh.average_recovery_time.toFixed(1) + 's' : 'N/A'}</td>"""

if "wh.success_rate" not in content:
    content = content.replace(old_table_body, new_table_body)

# Add Agent Decision Metrics to Recovery Summary
old_recovery_summary = """                    <h4 style={{ marginTop: '1rem' }}>Strategies</h4>
                    <ul style={{ listStyleType: 'none', padding: 0 }}>
                        {Object.entries(recovery.strategies).length > 0 ? (
                            Object.entries(recovery.strategies).map(([strat, count]) => (
                                <li key={strat}>{strat}: {count}</li>
                            ))
                        ) : (
                            <li>No recovery strategies used yet.</li>
                        )}
                    </ul>"""

new_recovery_summary = """                    <h4 style={{ marginTop: '1rem' }}>Agent Decision Metrics</h4>
                    <ul style={{ listStyleType: 'none', padding: 0 }}>
                        {Object.entries(recovery.strategies).length > 0 ? (
                            Object.entries(recovery.strategies).map(([strat, count]) => (
                                <li key={strat}>{strat}: {count}</li>
                            ))
                        ) : (
                            <li>No recovery strategies used yet.</li>
                        )}
                    </ul>"""

if "Agent Decision Metrics" not in content:
    content = content.replace(old_recovery_summary, new_recovery_summary)

with open('frontend/src/pages/Dashboard.jsx', 'w') as f:
    f.write(content)
print("Successfully patched Dashboard.jsx")
