import React, { useState } from 'react';
import { authFetch } from './api';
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
import ProjectPipeline from './pages/ProjectPipeline';
import SkillGaps from './pages/SkillGaps';
import RSAManager from './pages/RSAManager';
import AuditLogs from './pages/AuditLogs';
import Escalations from './pages/Escalations';
import UserManagement from './pages/UserManagement';

function App() {
  const [user, setUser]               = useState(null);
  const [currentPage, setCurrentPage] = useState('dashboard');
  const [email, setEmail]             = useState('alex@techcorp.com');
  const [password, setPassword]       = useState('');
  const [loading, setLoading]         = useState(false);
  const [error, setError]             = useState('');
  const [queryCounts, setQueryCounts] = useState({ myQueries: 0, assigned: 0, escalations: 0 });
  const queryCountIntervalRef = React.useRef(null);

  // Fetch live badge counts for the sidebar
  const fetchQueryCounts = async (loggedUser) => {
    if (!loggedUser) return;
    try {
      if (loggedUser.role === 'employee') {
        const res = await authFetch(`/queries/${loggedUser.id}?role=employee`, {}, loggedUser.token);
        if (res.ok) {
          const data = await res.json();
          const active = Array.isArray(data) ? data.filter(q => !q.status?.toLowerCase().includes('resolv')).length : 0;
          setQueryCounts(prev => ({ ...prev, myQueries: active }));
        }
      } else if (loggedUser.role === 'bench') {
        const res = await authFetch(`/queries/${loggedUser.id}?role=bench`, {}, loggedUser.token);
        if (res.ok) {
          const data = await res.json();
          const active = Array.isArray(data) ? data.filter(q => !q.status?.toLowerCase().includes('resolv')).length : 0;
          setQueryCounts(prev => ({ ...prev, assigned: active }));
        }
      } else if (loggedUser.role === 'hr' || loggedUser.role === 'admin') {
        const res = await authFetch(`/queries/${loggedUser.id}?role=${loggedUser.role}`, {}, loggedUser.token);
        if (res.ok) {
          const data = await res.json();
          const escalated = Array.isArray(data) ? data.filter(q => q.status?.toLowerCase().includes('escalat')).length : 0;
          setQueryCounts(prev => ({ ...prev, escalations: escalated }));
        }
      }
    } catch (e) {
      // Silently fail — badge counts are non-critical
    }
  };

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
      // Fix #18 — use authFetch (reads VITE_API_BASE_URL)
      const res = await authFetch('/login', {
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
      // Start badge count polling
      fetchQueryCounts(data);
      queryCountIntervalRef.current = setInterval(() => fetchQueryCounts(data), 15000);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    try {
      await authFetch('/logout', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${user?.token}` },
      });
    } catch {}
    if (queryCountIntervalRef.current) clearInterval(queryCountIntervalRef.current);
    setUser(null);
    setQueryCounts({ myQueries: 0, assigned: 0, escalations: 0 });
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

  /* ── Lock screen: shown when bench expert is locked by HR ── */
  if (user && user.locked_by) {
    return (
      <div id="auth-screen">
        <div className="auth-box" style={{ textAlign: 'center', maxWidth: '480px' }}>
          <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🔒</div>
          <div className="auth-title" style={{ color: 'var(--accent5)' }}>Account Locked</div>
          <div className="auth-sub" style={{ marginBottom: '1.5rem', lineHeight: 1.7 }}>
            Your account has been temporarily locked by HR because you have been assigned to a project.
            You will regain access once HR unlocks your account.
          </div>
          <div style={{ padding: '12px 16px', background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', borderRadius: '10px', fontSize: '13px', color: 'var(--text2)', marginBottom: '1.5rem' }}>
            <div style={{ fontWeight: 600, marginBottom: '4px' }}>What to do?</div>
            Contact your HR manager to release you from the current project assignment.
          </div>
          <button className="btn-primary" onClick={handleLogout}>Sign Out</button>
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
        <Sidebar role={user.role} currentPage={currentPage} onNavigate={navigate} counts={queryCounts} />
        <div id="content">
          {/* Employee */}
          {currentPage === 'dashboard'   && <Dashboard      user={user} onNavigate={navigate} />}
          {currentPage === 'my-queries'  && <MyQueries      user={user} onNavigate={navigate} />}
          {currentPage === 'raise-query' && <RaiseQuery     user={user} />}
          {currentPage === 'chat'        && <Chat           user={user} queryId={getCurrentQueryId()} onBack={() => navigate(user.role === 'bench' ? 'assigned' : 'my-queries')} />}

          {/* Bench */}
          {currentPage === 'bench-dashboard' && <BenchDashboard  user={user} onNavigate={navigate} />}
          {currentPage === 'assigned'        && <AssignedQueries user={user} onNavigate={navigate} />}

          {/* HR / Admin */}
          {currentPage === 'analytics'   && <Analytics   user={user} />}
          {currentPage === 'bench-pool'  && <BenchPool  user={user} />}
          {currentPage === 'project-pipeline' && <ProjectPipeline user={user} />}
          {currentPage === 'skill-gaps'  && <SkillGaps  user={user} />}
          {currentPage === 'rsa-manager' && <RSAManager  user={user} />}
          {currentPage === 'audit-logs'  && <AuditLogs   user={user} />}
          {currentPage === 'escalations' && <Escalations user={user} />}
          {currentPage === 'user-mgmt'   && <UserManagement user={user} />}
        </div>
      </div>
    </div>
  );
}

export default App;
