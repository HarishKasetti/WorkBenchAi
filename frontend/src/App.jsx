import React, { useState } from 'react';
import './index.css';

import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';

// Employee
import Dashboard from './pages/Dashboard';
import MyQueries from './pages/MyQueries';
import RaiseQuery from './pages/RaiseQuery';
import Chat from './pages/Chat';

// Bench
import BenchDashboard from './pages/BenchDashboard';
import AssignedQueries from './pages/AssignedQueries';

// HR / Admin
import Analytics from './pages/Analytics';
import BenchPool from './pages/BenchPool';
import SkillGaps from './pages/SkillGaps';
import RSAManager from './pages/RSAManager';
import AuditLogs from './pages/AuditLogs';
import Escalations from './pages/Escalations';

function App() {
  const [user, setUser]               = useState(null);
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [email, setEmail]             = useState('alex@techcorp.com');
  const [password, setPassword]       = useState('password123');
  const [loading, setLoading]         = useState(false);
  const [error, setError]             = useState('');

  /* ── Role cards ── */
  const ROLE_EMAILS = {
    employee: 'alex@techcorp.com',
    bench:    'priya@techcorp.com',
    hr:       'divya@techcorp.com',
    admin:    'kiran@techcorp.com',
  };

  const handleLogin = async (e) => {
    if (e) e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await fetch('http://localhost:8000/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      if (!res.ok) throw new Error('Invalid credentials');
      const data = await res.json();
      setUser(data);
      // Default landing page per role
      if (data.role === 'hr' || data.role === 'admin') setCurrentPage('analytics');
      else if (data.role === 'bench')                  setCurrentPage('bench-dashboard');
      else                                             setCurrentPage('dashboard');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    try { await fetch('http://localhost:8000/logout', { method: 'POST' }); } catch {}
    setUser(null);
    setCurrentPage('dashboard');
  };

  /* ── Auth screen ── */
  if (!user) {
    return (
      <div id="auth-screen">
        <div className="auth-box">
          <div className="logo">
            <div className="logo-icon">🤖</div>
            <div>
              <div className="logo-text">BenchAI</div>
              <div className="logo-sub">SMART WORKFORCE PLATFORM</div>
            </div>
          </div>
          <div className="auth-title">Welcome back</div>
          <div className="auth-sub">Sign in to access your portal</div>

          {/* Role selector */}
          <div className="role-grid">
            {Object.entries(ROLE_EMAILS).map(([role, mail]) => (
              <div
                key={role}
                className={`role-card ${email === mail ? 'active' : ''}`}
                onClick={() => setEmail(mail)}
              >
                <div className="role-icon">
                  {role === 'employee' ? '👤' : role === 'bench' ? '🛡️' : role === 'hr' ? '📊' : '⚙️'}
                </div>
                <div className="role-name">
                  {role === 'employee' ? 'Employee' : role === 'bench' ? 'Bench Expert' : role === 'hr' ? 'HR Manager' : 'Admin'}
                </div>
                <div className="role-desc">
                  {role === 'employee' ? 'Raise queries' : role === 'bench' ? 'Resolve queries' : role === 'hr' ? 'Analytics & oversight' : 'System control'}
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={handleLogin}>
            <div className="form-group">
              <label className="form-label">EMAIL</label>
              <input className="form-input" type="email" value={email}
                onChange={e => setEmail(e.target.value)} required />
            </div>
            <div className="form-group">
              <label className="form-label">PASSWORD</label>
              <input className="form-input" type="password" value={password}
                onChange={e => setPassword(e.target.value)} required />
            </div>
            {error && (
              <div style={{ color: 'var(--accent5)', fontSize: '11px', marginBottom: '1rem' }}>{error}</div>
            )}
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? 'Signing in...' : 'Sign In →'}
            </button>
          </form>
          <div className="demo-hint">🔐 RSA-2048 encrypted session · All chats E2E encrypted</div>
        </div>
      </div>
    );
  }

  /* ── Main app ── */
  const navigate = (page, params = {}) => {
    setCurrentPage(page);
    // Store any params like queryId in state or URL
    if (params.queryId) {
      window.sessionStorage.setItem('currentQueryId', params.queryId);
    }
  };

  const getCurrentQueryId = () => window.sessionStorage.getItem('currentQueryId');

  return (
    <div id="root">
      <Topbar user={user} onLogout={handleLogout} />
      <div id="main-layout">
        <Sidebar role={user.role} currentPage={currentPage} onNavigate={navigate} />
        <div id="content">
          {/* Employee */}
          {currentPage === 'dashboard'   && <Dashboard      user={user} onNavigate={navigate} />}
          {currentPage === 'my-queries'  && <MyQueries      onNavigate={navigate} />}
          {currentPage === 'raise-query' && <RaiseQuery     user={user} />}
          {currentPage === 'chat'        && <Chat           user={user} queryId={getCurrentQueryId()} onBack={() => navigate(user.role === 'bench' ? 'assigned' : 'my-queries')} />}

          {/* Bench */}
          {currentPage === 'bench-dashboard' && <BenchDashboard  user={user} onNavigate={navigate} />}
          {currentPage === 'assigned'        && <AssignedQueries onNavigate={navigate} />}

          {/* HR / Admin */}
          {currentPage === 'analytics'   && <Analytics   user={user} />}
          {currentPage === 'bench-pool'  && <BenchPool />}
          {currentPage === 'skill-gaps'  && <SkillGaps />}
          {currentPage === 'rsa-manager' && <RSAManager  user={user} />}
          {currentPage === 'audit-logs'  && <AuditLogs   user={user} />}
          {currentPage === 'escalations' && <Escalations user={user} />}
        </div>
      </div>
    </div>
  );
}

export default App;
