import re

with open('frontend/src/pages/IncidentsPage.jsx', 'r') as f:
    content = f.read()

# Add new states
content = re.sub(
    r'const \[analyzing, setAnalyzing\] = useState\(false\);',
    "const [analyzing, setAnalyzing] = useState(false);\n    const [executing, setExecuting] = useState(false);\n    const [attempts, setAttempts] = useState([]);\n    const [executionResult, setExecutionResult] = useState('');",
    content
)

# Update handleViewIncident to fetch attempts
fetch_attempts_code = """
            try {
                const atts = await RecoveryService.getAttempts(id);
                setAttempts(atts);
            } catch (err) {
                setAttempts([]);
            }
"""
content = content.replace("setView('detail');", fetch_attempts_code + "\n            setView('detail');")

# Add handleExecuteRecovery function
execute_func = """
    const handleExecuteRecovery = async () => {
        if (!window.confirm(`Are you sure you want to execute this recovery plan?\\n\\nStrategy: ${recoveryPlan.strategy}\\nIncident: ${currentIncident.id}\\nFailed Step: ${currentIncident.failed_step}\\nRemaining Retries: ${recoveryPlan.remaining_retries}`)) return;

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
"""
content = content.replace("const handleUpdateStatus =", execute_func + "\n    const handleUpdateStatus =")

# Update renderDetail to include the execute button and the attempts section
execute_button_code = """                                </div>
                                {recoveryPlan.status === 'PROPOSED' && (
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
                            </div>"""

content = content.replace(
    """                                </div>
                                <button onClick={handleAnalyzeRecovery} disabled={analyzing}>
                                    {analyzing ? 'Analyzing...' : 'Re-Analyze Recovery'}
                                </button>
                            </div>""",
    execute_button_code
)

attempts_ui = """                <div style={{ marginTop: '1rem' }}>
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
"""
content = content.replace("                <div style={{ marginTop: '1rem' }}>\n                    <h3>Update Status</h3>", attempts_ui + "                    <h3>Update Status</h3>")

with open('frontend/src/pages/IncidentsPage.jsx', 'w') as f:
    f.write(content)
