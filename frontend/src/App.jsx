import { useState, useEffect } from 'react';
import './App.css';
import Workflows from './pages/Workflows';
import Dashboard from './pages/Dashboard';
import IncidentsPage from './pages/IncidentsPage';
import SettingsPage from './pages/SettingsPage';
import AuditLogsPage from './pages/AuditLogsPage';
import RecoveryHistoryPage from './pages/RecoveryHistory';


function App() {
  const [backendStatus, setBackendStatus] = useState('Connecting...');
  const [currentView, setCurrentView] = useState('dashboard');

  useEffect(() => {
    fetch('/api/health')
      .then(res => {
        if (!res.ok) throw new Error('Network response was not ok');
        return res.json();
      })
      .then(data => {
        if (data.status === 'healthy') {
          setBackendStatus('Backend Connected');
        } else {
          setBackendStatus('Backend Disconnected');
        }
      })
      .catch(error => {
        console.error("Health check failed:", error);
        setBackendStatus('Backend Disconnected');
      });
  }, []);

  const handleNav = (view, e) => {
    e.preventDefault();
    setCurrentView(view);
  };

  return (
    <div className="app-container">
      <nav className="sidebar">
        <h2 className="brand">WorkflowX</h2>
        <ul className="nav-links">
          <li><a href="#dashboard" className={currentView === 'dashboard' ? 'active' : ''} onClick={(e) => handleNav('dashboard', e)}>Dashboard</a></li>
          <li><a href="#workflows" className={currentView === 'workflows' ? 'active' : ''} onClick={(e) => handleNav('workflows', e)}>Workflows</a></li>
          <li><a href="#incidents" className={currentView === 'incidents' ? 'active' : ''} onClick={(e) => handleNav('incidents', e)}>Incidents</a></li>
          <li><a href="#recovery-history" className={currentView === 'recovery-history' ? 'active' : ''} onClick={(e) => handleNav('recovery-history', e)}>Recovery History</a></li>
          <li><a href="#audit-logs" className={currentView === 'audit-logs' ? 'active' : ''} onClick={(e) => handleNav('audit-logs', e)}>Audit Logs</a></li>
          <li><a href="#settings" className={currentView === 'settings' ? 'active' : ''} onClick={(e) => handleNav('settings', e)}>Settings</a></li>
        </ul>
      </nav>
      
      <main className="main-content">
        <header>
          <h1>WorkflowX</h1>
          <p className="subtitle">Autonomous Workflow Recovery Agent</p>
        </header>

        <section className="status-section">
          <div className={`status-badge ${backendStatus === 'Backend Connected' ? 'connected' : 'disconnected'}`}>
            {backendStatus}
          </div>
        </section>

        <section className="content-area">
          {currentView === 'dashboard' && <Dashboard />}
          {currentView === 'workflows' && <Workflows />}
          {currentView === 'incidents' && <IncidentsPage />}
          {currentView === 'recovery-history' && <RecoveryHistoryPage />}
          {currentView === 'audit-logs' && <AuditLogsPage />}
          {currentView === 'settings' && <SettingsPage />}
        </section>
      </main>
    </div>
  );
}

export default App;

