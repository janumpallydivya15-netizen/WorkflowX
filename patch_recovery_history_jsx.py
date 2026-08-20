import re

with open('frontend/src/pages/RecoveryHistory.jsx', 'r') as f:
    content = f.read()

# Add Agent Decision
old_detail_ui = """            <div>
                <button onClick={() => setSelectedAttempt(null)} style={{ marginBottom: '1rem' }}>&larr; Back to History</button>
                <h2>Recovery Detail</h2>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px' }}>
                    <div><strong>Recovery ID:</strong> {a.id}</div>"""

new_detail_ui = """            <div>
                <button onClick={() => setSelectedAttempt(null)} style={{ marginBottom: '1rem' }}>&larr; Back to History</button>
                
                <h2>Recovery Detail</h2>
                
                <h3>Agent Decision</h3>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px', marginBottom: '2rem' }}>
                    <div><strong>Failure:</strong> {a.failure_type}</div>
                    <div><strong>Strategy:</strong> {a.strategy}</div>
                    <div><strong>Confidence:</strong> {(a.confidence * 100).toFixed(0)}%</div>
                    <div><strong>Why:</strong> {a.reason}</div>
                    <div><strong>Retry Allowed:</strong> {a.retry_allowed ? 'Yes' : 'No'}</div>
                    <div><strong>Recommended Delay:</strong> {a.attempt_number > 1 ? 5 * (2**(a.attempt_number - 1)) : 5} seconds</div>
                    <div><strong>Human Intervention Required:</strong> {a.strategy === 'ESCALATE' || !a.retry_allowed ? 'Yes' : 'No'}</div>
                </div>

                <h3>Execution Details</h3>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', padding: '1rem', border: '1px solid #ccc', borderRadius: '4px' }}>
                    <div><strong>Recovery ID:</strong> {a.id}</div>"""

if "Agent Decision" not in content:
    content = content.replace(old_detail_ui, new_detail_ui)

# Add Recovery Duration
old_duration_ui = """                    <div><strong>Completed At:</strong> {a.completed_at ? new Date(a.completed_at + 'Z').toLocaleString() : 'N/A'}</div>
                    <div style={{ gridColumn: '1 / -1' }}><strong>Result:</strong> {a.result}</div>"""

new_duration_ui = """                    <div><strong>Completed At:</strong> {a.completed_at ? new Date(a.completed_at + 'Z').toLocaleString() : 'N/A'}</div>
                    <div><strong>Recovery Duration:</strong> {a.completed_at && a.started_at ? ((new Date(a.completed_at + 'Z') - new Date(a.started_at + 'Z')) / 1000).toFixed(1) + ' seconds' : 'N/A'}</div>
                    <div style={{ gridColumn: '1 / -1' }}><strong>Result:</strong> {a.result}</div>"""

if "Recovery Duration:" not in content:
    content = content.replace(old_duration_ui, new_duration_ui)

with open('frontend/src/pages/RecoveryHistory.jsx', 'w') as f:
    f.write(content)
print("Successfully patched RecoveryHistory.jsx")
