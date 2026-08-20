import React, { useState, useEffect } from 'react';
import { SettingsService, WorkflowService } from '../services/api';

function SettingsPage() {
    const [settings, setSettings] = useState(null);
    const [workflows, setWorkflows] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [successMsg, setSuccessMsg] = useState('');

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        try {
            setLoading(true);
            const [settingsData, workflowsData] = await Promise.all([
                SettingsService.get(),
                WorkflowService.getAll()
            ]);
            setSettings(settingsData);
            setWorkflows(workflowsData);
            setError(null);
        } catch (err) {
            setError('Failed to load settings data.');
        } finally {
            setLoading(false);
        }
    };

    const handleSettingChange = (field, value) => {
        setSettings({ ...settings, [field]: value });
    };

    const handleWorkflowChange = (id, field, value) => {
        setWorkflows(workflows.map(wf => wf.id === id ? { ...wf, [field]: value } : wf));
    };

    const saveGlobalSettings = async () => {
        try {
            if (settings.max_retries < 0) throw new Error("Maximum retries cannot be negative.");
            if (settings.initial_delay_seconds < 0) throw new Error("Initial retry delay cannot be negative.");
            if (settings.max_backoff_delay_seconds < 0) throw new Error("Maximum backoff delay cannot be negative.");
            if (!settings.backoff_strategy) throw new Error("Backoff strategy is required.");

            await SettingsService.update(settings);
            
            // Also save workflow changes
            for (const wf of workflows) {
                await WorkflowService.update(wf.id, {
                    max_retries: wf.max_retries,
                    recovery_strategy: wf.recovery_strategy || null,
                    auto_recovery_enabled: wf.auto_recovery_enabled
                });
            }

            setSuccessMsg('Settings saved successfully!');
            setTimeout(() => setSuccessMsg(''), 3000);
            setError(null);
        } catch (err) {
            setError(err.message || 'Failed to save settings.');
        }
    };

    const resetSettings = async () => {
        if (!window.confirm("Are you sure you want to reset to defaults?")) return;
        try {
            await SettingsService.reset();
            await loadData();
            setSuccessMsg('Settings reset to defaults.');
            setTimeout(() => setSuccessMsg(''), 3000);
            setError(null);
        } catch (err) {
            setError('Failed to reset settings.');
        }
    };

    if (loading) return <div style={{ padding: '1rem' }}>Loading settings...</div>;
    if (error) return <div style={{ padding: '1rem', color: 'red' }}>{error}</div>;
    if (!settings) return null;

    const sectionStyle = {
        padding: '1.5rem',
        border: '1px solid #ddd',
        borderRadius: '6px',
        marginBottom: '2rem',
        backgroundColor: '#fff'
    };

    const gridStyle = {
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '1rem',
        marginBottom: '1rem'
    };

    const labelStyle = {
        display: 'block',
        fontWeight: 'bold',
        marginBottom: '0.25rem'
    };

    const inputStyle = {
        width: '100%',
        padding: '0.5rem',
        border: '1px solid #ccc',
        borderRadius: '4px'
    };

    return (
        <div style={{ padding: '2rem', maxWidth: '1000px', margin: '0 auto' }}>
            <h2>WorkflowX Settings & Recovery Configuration</h2>
            
            {successMsg && (
                <div style={{ padding: '1rem', backgroundColor: '#d4edda', color: '#155724', borderRadius: '4px', marginBottom: '1rem' }}>
                    {successMsg}
                </div>
            )}
            {error && (
                <div style={{ padding: '1rem', backgroundColor: '#f8d7da', color: '#721c24', borderRadius: '4px', marginBottom: '1rem' }}>
                    {error}
                </div>
            )}

            <div style={sectionStyle}>
                <h3>General Recovery Settings</h3>
                <div style={gridStyle}>
                    <div>
                        <label style={labelStyle}>Automatic Recovery Enabled</label>
                        <input 
                            type="checkbox" 
                            checked={settings.auto_recovery_enabled}
                            onChange={(e) => handleSettingChange('auto_recovery_enabled', e.target.checked)}
                        />
                    </div>
                    <div>
                        <label style={labelStyle}>Retry Enabled</label>
                        <input 
                            type="checkbox" 
                            checked={settings.retry_enabled}
                            onChange={(e) => handleSettingChange('retry_enabled', e.target.checked)}
                        />
                    </div>
                </div>
            </div>

            <div style={sectionStyle}>
                <h3>Retry & Backoff Configuration</h3>
                <div style={gridStyle}>
                    <div>
                        <label style={labelStyle}>Maximum Retry Attempts</label>
                        <input 
                            type="number" 
                            style={inputStyle}
                            value={settings.max_retries}
                            onChange={(e) => handleSettingChange('max_retries', parseInt(e.target.value) || 0)}
                        />
                    </div>
                    <div>
                        <label style={labelStyle}>Initial Retry Delay (seconds)</label>
                        <input 
                            type="number" 
                            style={inputStyle}
                            value={settings.initial_delay_seconds}
                            onChange={(e) => handleSettingChange('initial_delay_seconds', parseInt(e.target.value) || 0)}
                        />
                    </div>
                    <div>
                        <label style={labelStyle}>Backoff Strategy</label>
                        <select 
                            style={inputStyle}
                            value={settings.backoff_strategy}
                            onChange={(e) => handleSettingChange('backoff_strategy', e.target.value)}
                        >
                            <option value="RETRY_WITH_BACKOFF">RETRY_WITH_BACKOFF</option>
                            <option value="CONSTANT">CONSTANT</option>
                        </select>
                    </div>
                    <div>
                        <label style={labelStyle}>Maximum Backoff Delay (seconds)</label>
                        <input 
                            type="number" 
                            style={inputStyle}
                            value={settings.max_backoff_delay_seconds}
                            onChange={(e) => handleSettingChange('max_backoff_delay_seconds', parseInt(e.target.value) || 0)}
                        />
                    </div>
                </div>
            </div>

            <div style={sectionStyle}>
                <h3>Failure Recovery Rules</h3>
                <p>The system uses intelligent mapping to execute appropriate recovery strategies per failure type.</p>
                <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '1rem' }}>
                    <thead>
                        <tr style={{ backgroundColor: '#f5f5f5' }}>
                            <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Failure Type</th>
                            <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Recovery Strategy</th>
                            <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>API_503, TIMEOUT, DEPENDENCY</td>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>RETRY_WITH_BACKOFF</td>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>Automatically recoverable</td>
                        </tr>
                        <tr>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>AUTH_401, CONFIGURATION</td>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>ESCALATE</td>
                            <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>Human intervention required</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div style={sectionStyle}>
                <h3>Workflow Defaults</h3>
                <p>Configure default recovery policies for specific workflows.</p>
                <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '1rem' }}>
                        <thead>
                            <tr style={{ backgroundColor: '#f5f5f5' }}>
                                <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Workflow Name</th>
                                <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Criticality</th>
                                <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Max Retries</th>
                                <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Recovery Strategy</th>
                                <th style={{ padding: '0.5rem', border: '1px solid #ddd', textAlign: 'left' }}>Auto Recovery</th>
                            </tr>
                        </thead>
                        <tbody>
                            {workflows.map(wf => (
                                <tr key={wf.id}>
                                    <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>{wf.name}</td>
                                    <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>{wf.criticality}</td>
                                    <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>
                                        <input 
                                            type="number" 
                                            style={{ width: '60px' }} 
                                            value={wf.max_retries === null ? '' : wf.max_retries} 
                                            onChange={(e) => handleWorkflowChange(wf.id, 'max_retries', e.target.value === '' ? null : parseInt(e.target.value))}
                                        />
                                    </td>
                                    <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>
                                        <select 
                                            value={wf.recovery_strategy || ''} 
                                            onChange={(e) => handleWorkflowChange(wf.id, 'recovery_strategy', e.target.value || null)}
                                        >
                                            <option value="">Global Default</option>
                                            <option value="RETRY_WITH_BACKOFF">RETRY_WITH_BACKOFF</option>
                                            <option value="ESCALATE">ESCALATE</option>
                                        </select>
                                    </td>
                                    <td style={{ padding: '0.5rem', border: '1px solid #ddd' }}>
                                        <select 
                                            value={wf.auto_recovery_enabled === null ? '' : wf.auto_recovery_enabled.toString()} 
                                            onChange={(e) => handleWorkflowChange(wf.id, 'auto_recovery_enabled', e.target.value === '' ? null : e.target.value === 'true')}
                                        >
                                            <option value="">Global Default</option>
                                            <option value="true">Enabled</option>
                                            <option value="false">Disabled</option>
                                        </select>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem', marginBottom: '2rem' }}>
                <button 
                    style={{ padding: '0.75rem 1.5rem', backgroundColor: '#007bff', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '1rem' }} 
                    onClick={saveGlobalSettings}
                >
                    Save Settings
                </button>
                <button 
                    style={{ padding: '0.75rem 1.5rem', backgroundColor: '#6c757d', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '1rem' }} 
                    onClick={resetSettings}
                >
                    Reset to Defaults
                </button>
            </div>
        </div>
    );
}

export default SettingsPage;
