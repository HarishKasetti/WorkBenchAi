import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const SKILL_OPTIONS = ['Python', 'React', 'Java', 'Spring Boot', 'Node.js', 'AWS', 'Kubernetes',
  'Docker', 'Machine Learning', 'TypeScript', 'Angular', 'MongoDB', 'PostgreSQL',
  'DevOps', 'CI/CD', 'Flutter', 'Mobile', 'Wellness', 'Coaching', 'HR', 'Mental Health'];

const UserManagement = ({ user }) => {
  const [users, setUsers]       = useState([]);
  const [loading, setLoading]   = useState(true);
  const [form, setForm]         = useState({ name: '', email: '', role: 'employee', password: '', skills: [] });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError]       = useState('');
  const [success, setSuccess]   = useState('');
  const [filterRole, setFilterRole] = useState('all');

  const canCreateHR = user?.role === 'admin';

  const roleOptions = canCreateHR
    ? [{ value: 'employee', label: '👤 Employee' }, { value: 'bench', label: '🛡️ Bench Expert' }, { value: 'hr', label: '📊 HR Manager' }]
    : [{ value: 'employee', label: '👤 Employee' }, { value: 'bench', label: '🛡️ Bench Expert' }];

  const fetchUsers = async () => {
    try {
      const res = await authFetch('/users', {}, user?.token);
      if (res.ok) {
        const data = await res.json();
        setUsers(data);
      } else {
        setUsers([]);
      }
    } catch (e) {
      console.error('Failed to fetch users:', e);
      setUsers([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchUsers(); }, [user]);

  const toggleSkill = (skill) => {
    setForm(prev => ({
      ...prev,
      skills: prev.skills.includes(skill)
        ? prev.skills.filter(s => s !== skill)
        : [...prev.skills, skill],
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setSubmitting(true);
    try {
      const res = await authFetch('/users', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      }, user?.token);
      const data = await res.json();
      if (!res.ok) {
        setError(data.detail || 'Failed to create user');
      } else {
        setSuccess(`✅ ${data.name} (${data.role}) created successfully! ID: ${data.id} — Password: ${form.password}`);
        setForm({ name: '', email: '', role: 'employee', password: '', skills: [] });
        fetchUsers();
      }
    } catch (e) {
      setError('Network error. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  const filteredUsers = users.filter(u =>
    filterRole === 'all' || u.role === filterRole
  );

  return (
    <div>
      <div className="page-header">
        <div className="page-title">User Management</div>
        <div className="page-sub">
          {user?.role === 'admin' ? 'Add employees, bench experts, and HR managers' : 'Add employees and bench experts'}
        </div>
      </div>

      <div className="two-col">
        {/* Add User Form */}
        <div className="card">
          <div className="card-title">➕ Add New User</div>
          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div>
              <label className="form-label">FULL NAME</label>
              <input
                className="form-input"
                placeholder="e.g. Priya Sharma"
                value={form.name}
                onChange={e => setForm(p => ({ ...p, name: e.target.value }))}
                required
              />
            </div>
            <div>
              <label className="form-label">WORK EMAIL</label>
              <input
                className="form-input"
                type="email"
                placeholder="e.g. priya@techcorp.com"
                value={form.email}
                onChange={e => setForm(p => ({ ...p, email: e.target.value }))}
                required
              />
            </div>
            <div>
              <label className="form-label">ROLE</label>
              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                {roleOptions.map(opt => (
                  <button
                    key={opt.value}
                    type="button"
                    className={`small-btn ${form.role === opt.value ? 'primary' : ''}`}
                    onClick={() => setForm(p => ({ ...p, role: opt.value, skills: [] }))}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>
            {(form.role === 'bench') && (
              <div>
                <label className="form-label">SKILLS (select all that apply)</label>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '6px' }}>
                  {SKILL_OPTIONS.map(skill => (
                    <span
                      key={skill}
                      onClick={() => toggleSkill(skill)}
                      style={{
                        padding: '4px 10px', borderRadius: '12px', fontSize: '12px',
                        cursor: 'pointer', fontWeight: 500,
                        background: form.skills.includes(skill) ? 'linear-gradient(135deg, var(--accent), var(--accent2))' : 'var(--bg2)',
                        color: form.skills.includes(skill) ? '#fff' : 'var(--text2)',
                        border: `1px solid ${form.skills.includes(skill) ? 'transparent' : 'var(--border)'}`,
                        transition: 'all 0.2s',
                      }}
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}
            <div>
              <label className="form-label">TEMPORARY PASSWORD</label>
              <input
                className="form-input"
                type="text"
                placeholder="They can change this after first login"
                value={form.password}
                onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                required
                minLength={6}
              />
            </div>
            {error && (
              <div style={{ padding: '10px 14px', background: 'rgba(239,68,68,0.12)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: '8px', fontSize: '13px', color: 'var(--accent5)' }}>
                {error}
              </div>
            )}
            {success && (
              <div style={{ padding: '10px 14px', background: 'rgba(16,185,129,0.1)', border: '1px solid rgba(16,185,129,0.3)', borderRadius: '8px', fontSize: '13px', color: 'var(--accent3)', whiteSpace: 'pre-wrap' }}>
                {success}
              </div>
            )}
            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting ? 'Creating...' : `Create ${form.role === 'bench' ? 'Bench Expert' : form.role === 'hr' ? 'HR Manager' : 'Employee'} →`}
            </button>
          </form>
        </div>

        {/* Current Users */}
        <div className="card">
          <div className="card-title" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span>All System Users</span>
            <span style={{ fontSize: '11px', color: 'var(--text3)', fontWeight: 400 }}>{filteredUsers.length} total</span>
          </div>

          <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
            <button className={`small-btn ${filterRole === 'all' ? 'primary' : ''}`} onClick={() => setFilterRole('all')}>All Roles</button>
            <button className={`small-btn ${filterRole === 'bench' ? 'primary' : ''}`} onClick={() => setFilterRole('bench')}>Bench</button>
            <button className={`small-btn ${filterRole === 'employee' ? 'primary' : ''}`} onClick={() => setFilterRole('employee')}>Employees</button>
            <button className={`small-btn ${filterRole === 'hr' ? 'primary' : ''}`} onClick={() => setFilterRole('hr')}>HR</button>
          </div>

          {loading && <div className="small muted">Loading...</div>}
          {!loading && filteredUsers.length === 0 && (
            <div className="small muted" style={{ padding: '1rem', textAlign: 'center' }}>No users found for this role.</div>
          )}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '500px', overflowY: 'auto' }}>
            {filteredUsers.map((u, idx) => (
              <div key={u.id} style={{
                padding: '12px', borderRadius: '10px', background: 'var(--bg2)',
                display: 'flex', alignItems: 'center', gap: '12px',
                border: '1px solid var(--border)'
              }}>
                <div style={{
                  width: '36px', height: '36px', borderRadius: '50%', flexShrink: 0,
                  background: `linear-gradient(135deg, var(--accent), var(--accent2))`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '14px', fontWeight: 700, color: '#fff',
                }}>
                  {(u.name || '').split(' ').map(p => p[0]).join('').substring(0, 2).toUpperCase()}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 600, fontSize: '13px' }}>{u.name}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text3)' }}>
                    {u.id} · {u.role}
                  </div>
                  {u.skills?.length > 0 && (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '4px' }}>
                      {u.skills.slice(0, 3).map(s => (
                        <span key={s} style={{ fontSize: '10px', padding: '2px 6px', borderRadius: '8px', background: 'rgba(99,131,255,0.12)', color: 'var(--accent)' }}>{s}</span>
                      ))}
                    </div>
                  )}
                </div>
                <div style={{ textAlign: 'right', fontSize: '11px' }}>
                  <div style={{ color: u.is_online ? 'var(--accent3)' : 'var(--text3)', fontWeight: 600 }}>
                    {u.is_online ? '🟢 Online' : '⚫ Offline'}
                  </div>
                  <div style={{ color: 'var(--text3)', marginTop: '2px' }}>
                    ⭐ {(u.reputation || 0).toFixed(1)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserManagement;
