import React, { useState, useEffect } from 'react';
import { WorkflowService, ExecutionService } from '../services/api';
import './Workflows.css';

function Workflows() {
    const [view, setView] = useState('list'); // 'list', 'create', 'edit', 'detail', 'step-create', 'step-edit'
    const [workflows, setWorkflows] = useState([]);
    const [currentWorkflow, setCurrentWorkflow] = useState(null);
    const [currentStep, setCurrentStep] = useState(null);
    const [executions, setExecutions] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);

    // Form states
    const [formData, setFormData] = useState({});
    const [stepFormData, setStepFormData] = useState({});

    useEffect(() => {
        if (view === 'list') {
            loadWorkflows();
        }
    }, [view]);

    const loadWorkflows = async () => {
        setLoading(true);
        setError(null);
        try {
            const data = await WorkflowService.getAll();
            setWorkflows(data);
        } catch (err) {
            setError(err.message || 'Unable to connect to WorkflowX backend. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const loadWorkflowDetail = async (id) => {
        setLoading(true);
        setError(null);
        try {
            const data = await WorkflowService.get(id);
            const steps = await WorkflowService.getSteps(id);
            setCurrentWorkflow({ ...data, steps });
            await loadExecutions();
        } catch (err) {
            setError(err.message || 'Unable to load workflow.');
        } finally {
            setLoading(false);
        }
    };

    const loadExecutions = async () => {
        try {
            const data = await ExecutionService.getAll();
            setExecutions(data.filter(e => e.workflow_id === currentWorkflow?.id || !currentWorkflow));
        } catch (err) {
            console.error('Failed to load executions:', err);
        }
    };

    const handleCreateWorkflow = async (e) => {
        e.preventDefault();
        setError(null);
        try {
            await WorkflowService.create(formData);
            setSuccess('Workflow created successfully.');
            setView('list');
        } catch (err) {
            setError(err.message);
        }
    };

    const handleUpdateWorkflow = async (e) => {
        e.preventDefault();
        setError(null);
        try {
            await WorkflowService.update(currentWorkflow.id, formData);
            setSuccess('Workflow updated successfully.');
            setView('list');
        } catch (err) {
            setError(err.message);
        }
    };

    const handleDeleteWorkflow = async (id) => {
        if (!window.confirm("Are you sure you want to delete this workflow?")) return;
        try {
            await WorkflowService.delete(id);
            setSuccess('Workflow deleted.');
            loadWorkflows();
        } catch (err) {
            setError(err.message);
        }
    };

    const handleStatusChange = async (id, status) => {
        try {
            await WorkflowService.updateStatus(id, status);
            if (view === 'list') loadWorkflows();
            if (view === 'detail') loadWorkflowDetail(id);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleCreateStep = async (e) => {
        e.preventDefault();
        setError(null);
        try {
            const payload = { ...stepFormData };
            if (payload.configuration) {
                payload.configuration = JSON.parse(payload.configuration);
            }
            await WorkflowService.createStep(currentWorkflow.id, payload);
            setSuccess('Step added successfully.');
            setView('detail');
            loadWorkflowDetail(currentWorkflow.id);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleUpdateStep = async (e) => {
        e.preventDefault();
        setError(null);
        try {
            const payload = { ...stepFormData };
            if (payload.configuration && typeof payload.configuration === 'string') {
                payload.configuration = JSON.parse(payload.configuration);
            }
            await WorkflowService.updateStep(currentWorkflow.id, currentStep.id, payload);
            setSuccess('Step updated successfully.');
            setView('detail');
            loadWorkflowDetail(currentWorkflow.id);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleDeleteStep = async (stepId) => {
        if (!window.confirm("Are you sure you want to delete this step?")) return;
        try {
            await WorkflowService.deleteStep(currentWorkflow.id, stepId);
            setSuccess('Step deleted.');
            loadWorkflowDetail(currentWorkflow.id);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleRunWorkflow = async () => {
        if (!window.confirm("Are you sure you want to run this workflow?")) return;
        setError(null);
        setSuccess(null);
        try {
            const result = await ExecutionService.start(currentWorkflow.id);
            if (result.status === 'FAILED') {
                setError(`Workflow execution failed.\n\nFailed Step:\n${result.current_step}\n\nError:\n${result.error_message}`);
            } else {
                setSuccess('Workflow executed successfully.');
            }
            await loadExecutions();
        } catch (err) {
            setError(err.message || 'Failed to execute workflow.');
        }
    };

    // Rendering Helpers
    const renderList = () => (
        <div className="workflow-view">
            <div className="header-row">
                <h2>Workflows</h2>
                <button onClick={() => { setFormData({ name: '', description: '', criticality: 'MEDIUM', max_retries: 3 }); setView('create'); setError(null); }}>+ Create Workflow</button>
            </div>
            {loading && <p>Loading workflows...</p>}
            {!loading && workflows.length === 0 && (
                <div className="empty-state">
                    <p>No workflows created yet.</p>
                    <p>Create your first workflow to get started.</p>
                </div>
            )}
            {!loading && workflows.length > 0 && (
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Status</th>
                            <th>Criticality</th>
                            <th>Retries</th>
                            <th>Created</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {workflows.map(wf => (
                            <tr key={wf.id}>
                                <td>{wf.name}</td>
                                <td>{wf.status}</td>
                                <td>{wf.criticality}</td>
                                <td>{wf.max_retries}</td>
                                <td>{new Date(wf.created_at).toLocaleDateString()}</td>
                                <td>
                                    <button onClick={() => { loadWorkflowDetail(wf.id); setView('detail'); }}>View</button>
                                    <button onClick={() => { setCurrentWorkflow(wf); setFormData({ name: wf.name, description: wf.description || '', criticality: wf.criticality, max_retries: wf.max_retries }); setView('edit'); setError(null); }}>Edit</button>
                                    <button onClick={() => handleStatusChange(wf.id, wf.status === 'ACTIVE' ? 'DISABLED' : 'ACTIVE')}>
                                        {wf.status === 'ACTIVE' ? 'Disable' : 'Enable'}
                                    </button>
                                    <button className="danger" onClick={() => handleDeleteWorkflow(wf.id)}>Delete</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );

    const renderWorkflowForm = (isEdit) => (
        <div className="workflow-view">
            <h2>{isEdit ? 'Edit Workflow' : 'Create Workflow'}</h2>
            <form onSubmit={isEdit ? handleUpdateWorkflow : handleCreateWorkflow} className="data-form">
                <div className="form-group">
                    <label>Workflow Name</label>
                    <input required type="text" value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
                </div>
                <div className="form-group">
                    <label>Description</label>
                    <textarea value={formData.description || ''} onChange={e => setFormData({ ...formData, description: e.target.value })} />
                </div>
                <div className="form-group">
                    <label>Criticality</label>
                    <select value={formData.criticality || 'MEDIUM'} onChange={e => setFormData({ ...formData, criticality: e.target.value })}>
                        <option value="LOW">LOW</option>
                        <option value="MEDIUM">MEDIUM</option>
                        <option value="HIGH">HIGH</option>
                        <option value="CRITICAL">CRITICAL</option>
                    </select>
                </div>
                <div className="form-group">
                    <label>Maximum Retries</label>
                    <input type="number" min="0" max="10" value={formData.max_retries !== undefined ? formData.max_retries : 3} onChange={e => setFormData({ ...formData, max_retries: parseInt(e.target.value, 10) })} />
                </div>
                <div className="form-actions">
                    <button type="submit">{isEdit ? 'Update Workflow' : 'Create Workflow'}</button>
                    <button type="button" onClick={() => setView('list')}>Cancel</button>
                </div>
            </form>
        </div>
    );

    const renderDetail = () => {
        if (!currentWorkflow || loading) return <p>Loading workflow...</p>;
        return (
            <div className="workflow-view">
                <button onClick={() => setView('list')}>&larr; Back to List</button>
                <div className="detail-header">
                    <h2>{currentWorkflow.name}</h2>
                    <p>{currentWorkflow.description}</p>
                    <div className="badges">
                        <span>Status: {currentWorkflow.status}</span>
                        <span>Criticality: {currentWorkflow.criticality}</span>
                        <span>Retries: {currentWorkflow.max_retries}</span>
                    </div>
                    <div style={{ marginTop: '1rem' }}>
                        <button 
                            disabled={currentWorkflow.status !== 'ACTIVE'} 
                            onClick={handleRunWorkflow}
                            style={{ backgroundColor: currentWorkflow.status === 'ACTIVE' ? '#28a745' : '#6c757d', color: 'white' }}
                        >
                            ▶ Run Workflow
                        </button>
                    </div>
                </div>

                <div className="steps-section">
                    <div className="header-row">
                        <h3>Workflow Steps</h3>
                        <button onClick={() => { setStepFormData({ name: '', step_order: (currentWorkflow.steps?.length || 0) + 1, step_type: 'SIMULATED', configuration: '{}', is_enabled: true }); setView('step-create'); setError(null); }}>+ Add Step</button>
                    </div>
                    {currentWorkflow.steps && currentWorkflow.steps.length > 0 ? (
                        <table className="data-table">
                            <thead>
                                <tr>
                                    <th>Order</th>
                                    <th>Name</th>
                                    <th>Type</th>
                                    <th>Enabled</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {currentWorkflow.steps.map(step => (
                                    <tr key={step.id}>
                                        <td>{step.step_order}</td>
                                        <td>{step.name}</td>
                                        <td>{step.step_type}</td>
                                        <td>{step.is_enabled ? 'Yes' : 'No'}</td>
                                        <td>
                                            <button onClick={() => { setCurrentStep(step); setStepFormData({ name: step.name, step_order: step.step_order, step_type: step.step_type, configuration: JSON.stringify(step.configuration || {}), is_enabled: step.is_enabled }); setView('step-edit'); setError(null); }}>Edit</button>
                                            <button className="danger" onClick={() => handleDeleteStep(step.id)}>Delete</button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No steps added yet.</p>
                    )}
                </div>

                <div className="executions-section" style={{ marginTop: '2rem' }}>
                    <h3>Execution History</h3>
                    {executions && executions.length > 0 ? (
                        <table className="data-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Status</th>
                                    <th>Current Step</th>
                                    <th>Started</th>
                                    <th>Completed</th>
                                    <th>Error</th>
                                </tr>
                            </thead>
                            <tbody>
                                {executions.filter(e => e.workflow_id === currentWorkflow.id).map(exe => (
                                    <tr key={exe.id}>
                                        <td>#{exe.id}</td>
                                        <td>
                                            <span style={{
                                                fontWeight: 'bold',
                                                color: exe.status === 'SUCCESS' ? 'green' : (exe.status === 'FAILED' ? 'red' : 'orange')
                                            }}>{exe.status}</span>
                                        </td>
                                        <td>{exe.current_step || '-'}</td>
                                        <td>{new Date(exe.started_at).toLocaleString()}</td>
                                        <td>{exe.completed_at ? new Date(exe.completed_at).toLocaleString() : '-'}</td>
                                        <td>{exe.error_message || '-'}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <p>No executions recorded yet.</p>
                    )}
                </div>
            </div>
        );
    };

    const renderStepForm = (isEdit) => (
        <div className="workflow-view">
            <h2>{isEdit ? 'Edit Step' : 'Add Step'}</h2>
            <form onSubmit={isEdit ? handleUpdateStep : handleCreateStep} className="data-form">
                <div className="form-group">
                    <label>Step Name</label>
                    <input required type="text" value={stepFormData.name || ''} onChange={e => setStepFormData({ ...stepFormData, name: e.target.value })} />
                </div>
                <div className="form-group">
                    <label>Step Order</label>
                    <input required type="number" min="1" value={stepFormData.step_order || 1} onChange={e => setStepFormData({ ...stepFormData, step_order: parseInt(e.target.value, 10) })} />
                </div>
                <div className="form-group">
                    <label>Step Type</label>
                    <select value={stepFormData.step_type || 'SIMULATED'} onChange={e => setStepFormData({ ...stepFormData, step_type: e.target.value })}>
                        <option value="SIMULATED">SIMULATED</option>
                        <option value="API">API</option>
                        <option value="DATABASE">DATABASE</option>
                        <option value="TRANSFORM">TRANSFORM</option>
                    </select>
                </div>
                <div className="form-group">
                    <label>Configuration (JSON)</label>
                    <textarea rows="4" value={stepFormData.configuration || '{}'} onChange={e => setStepFormData({ ...stepFormData, configuration: e.target.value })} />
                </div>
                <div className="form-group checkbox">
                    <label>
                        <input type="checkbox" checked={stepFormData.is_enabled !== false} onChange={e => setStepFormData({ ...stepFormData, is_enabled: e.target.checked })} />
                        Enabled
                    </label>
                </div>
                <div className="form-actions">
                    <button type="submit">{isEdit ? 'Update Step' : 'Add Step'}</button>
                    <button type="button" onClick={() => setView('detail')}>Cancel</button>
                </div>
            </form>
        </div>
    );

    return (
        <div className="workflows-module">
            {error && <div className="error-alert" style={{ whiteSpace: 'pre-wrap' }}>{error}</div>}
            {success && <div className="success-alert">{success}</div>}

            {view === 'list' && renderList()}
            {view === 'create' && renderWorkflowForm(false)}
            {view === 'edit' && renderWorkflowForm(true)}
            {view === 'detail' && renderDetail()}
            {view === 'step-create' && renderStepForm(false)}
            {view === 'step-edit' && renderStepForm(true)}
        </div>
    );
}

export default Workflows;
