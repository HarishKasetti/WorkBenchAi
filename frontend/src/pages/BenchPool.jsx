import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

// Fix #9 — replaced 8 fake hardcoded experts with real data from GET /experts/status

const GRADIENTS = [
  'linear-gradient(135deg,var(--accent),var(--accent2))',
  'linear-gradient(135deg,#f59e0b,#ef4444)',
  'linear-gradient(135deg,var(--training),#06b6d4)',
  'linear-gradient(135deg,var(--mental),#8b5cf6)',
  'linear-gradient(135deg,#a78bfa,#ec4899)',
  'linear-gradient(135deg,#06b6d4,#3b82f6)',
  'linear-gradient(135deg,#f59e0b,#10b981)',
  'linear-gradient(135deg,#6383ff,#34d399)',
];

const getInitials = (name = '') =>
  name.split(' ').map(p => p[0]).join('').substring(0, 2).toUpperCase();

const availDot = (isOnline) =>
  isOnline
    ? { color: 'var(--accent3)', bg: 'var(--accent3)', label: 'Available' }
    : { color: 'var(--accent5)', bg: 'var(--accent5)', label: 'Offline' };

const BenchPool = ({ user }) => {
  const [experts, setExperts]       = useState([]);
  const [search, setSearch]         = useState('');
  const [filter, setFilter]         = useState('all');
  const [loading, setLoading]       = useState(true);
  const [projectInput, setProjectInput] = useState({});
  const [editingProject, setEditingProject] = useState(null);
  const [resumeModal, setResumeModal] = useState({ isOpen: false, data: null, loading: false, expertName: '' });

  const fetchExperts = async () => {
    try {
      const res = await authFetch('/experts/status', {}, user?.token);
      if (res.ok) {
        const data = await res.json();
        // Also fetch full user data with bench_since + assigned_project
        const enriched = await Promise.all(
          (Array.isArray(data) ? data : []).map(async (expert) => {
            const uRes = await authFetch(`/users/${expert.id}`, {}, user?.token);
            if (uRes.ok) {
              const uData = await uRes.json();
              return { ...expert, assigned_project: uData.assigned_project || null, bench_since: uData.bench_since || null };
            }
            return expert;
          })
        );
        setExperts(enriched);
      }
    } catch (e) {
      console.error('Failed to fetch experts:', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchExperts();
  }, [user]);

  const handleAssignProject = async (expertId, projectName) => {
    try {
      await authFetch(`/users/${expertId}/project`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ assigned_project: projectName }),
      }, user?.token);
      setEditingProject(null);
      setProjectInput({});
      await fetchExperts();
    } catch (e) {
      console.error('Failed to assign project:', e);
    }
  };

  const handleGenerateResume = async (eId, eName) => {
    setResumeModal({ isOpen: true, loading: true, data: null, expertName: eName });
    try {
      const res = await authFetch(`/users/${eId}/resume`, {}, user?.token);
      if (res.ok) {
        const data = await res.json();
        setResumeModal({ isOpen: true, loading: false, data, expertName: eName });
      } else {
        setResumeModal(prev => ({ ...prev, loading: false }));
      }
    } catch {
      setResumeModal(prev => ({ ...prev, loading: false }));
    }
  };

  const getBenchDays = (bench_since) => {
    if (!bench_since) return null;
    const days = Math.floor((Date.now() - new Date(bench_since).getTime()) / 86400000);
    return days;
  };

  const filtered = experts.filter(e => {
    const matchSearch =
      (e.name || '').toLowerCase().includes(search.toLowerCase()) ||
      (e.skills || []).some(s => s.toLowerCase().includes(search.toLowerCase()));
    if (filter === 'available') return matchSearch && e.is_online === true;
    if (filter === 'busy')      return matchSearch && !e.is_online;
    return matchSearch;
  });

  // Issue 5: Available = online AND not on a project
  const availCount = experts.filter(e => e.is_online && !e.assigned_project).length;
  const busyCount  = experts.filter(e => !e.is_online || e.assigned_project).length;
  const avgRating  = experts.length > 0
    ? (experts.reduce((s, e) => s + (e.reputation || 0), 0) / experts.length).toFixed(1)
    : '—';


  return (
    <div>
      <div className="page-header">
        <div className="page-title">Bench Employee Pool</div>
        <div className="page-sub">
          {loading ? 'Loading…' : `${experts.length} employees on bench`} · AI skill graph active
        </div>
      </div>

      {/* Stats row */}
      <div className="stats-row" style={{ gridTemplateColumns: 'repeat(4,1fr)' }}>
        <div className="stat-card">
          <div className="stat-label">TOTAL ON BENCH</div>
          <div className="stat-value" style={{ color: 'var(--accent)' }}>{experts.length}</div>
          <div className="stat-change muted">Active experts</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">AVAILABLE NOW</div>
          <div className="stat-value" style={{ color: 'var(--accent3)' }}>{availCount}</div>
          <div className="stat-change stat-up">Ready to assign</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">OFFLINE</div>
          <div className="stat-value" style={{ color: 'var(--accent5)' }}>{busyCount}</div>
          <div className="stat-change stat-down">Currently offline</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">AVG RATING</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{avgRating}★</div>
          <div className="stat-change stat-up">↑ Top talent pool</div>
        </div>
      </div>

      {/* Search + filter bar */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '1.25rem', alignItems: 'center' }}>
        <input
          className="form-input"
          style={{ maxWidth: '280px' }}
          placeholder="🔍  Search by name or skill..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        <div className="tabs" style={{ marginBottom: 0, border: 'none', gap: '6px' }}>
          {[['all','All'], ['available','Available'], ['busy','Offline']].map(([val, lbl]) => (
            <button
              key={val}
              className={`small-btn ${filter === val ? 'primary' : ''}`}
              onClick={() => setFilter(val)}
            >
              {lbl}
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="card" style={{ textAlign: 'center', padding: '2rem' }}>
          <div className="small muted">Loading bench experts…</div>
        </div>
      )}

      {/* Cards grid */}
      {!loading && (
        <div className="bench-grid">
          {filtered.map((e, idx) => {
            const dot        = availDot(e.is_online);
            const gradient   = GRADIENTS[idx % GRADIENTS.length];
            const initials   = getInitials(e.name);
            const loadPct    = e.max_workload > 0
              ? Math.round((e.workload / e.max_workload) * 100)
              : 0;
            const benchDays  = getBenchDays(e.bench_since);
            const isEditing  = editingProject === e.id;

            return (
              <div key={e.id} className="bench-card" style={{
                border: e.assigned_project ? '1px solid var(--accent4)' : undefined,
                opacity: e.assigned_project ? 0.92 : 1
              }}>
                <div className="bench-avatar" style={{ background: gradient }}>{initials}</div>
                <div className="bench-name">{e.name}</div>

                {/* Online status */}
                <div style={{ fontSize: '10px', color: dot.color, marginBottom: '0.3rem' }}>
                  <span style={{
                    display: 'inline-block', width: 7, height: 7, borderRadius: '50%',
                    background: dot.bg, marginRight: 4, verticalAlign: 'middle',
                  }} />
                  {dot.label}
                </div>

                {/* Project badge */}
                {e.assigned_project && (
                  <div style={{
                    fontSize: '10px', fontWeight: '600', color: 'var(--accent4)',
                    background: 'rgba(245,158,11,0.15)', borderRadius: '8px',
                    padding: '3px 8px', marginBottom: '0.4rem', display: 'inline-block'
                  }}>
                    📋 {e.assigned_project}
                  </div>
                )}

                {/* Bench aging badge */}
                {!e.assigned_project && benchDays !== null && (
                  <div style={{
                    fontSize: '10px', fontWeight: '600',
                    color: benchDays > 14 ? 'var(--accent5)' : 'var(--accent3)',
                    background: benchDays > 14 ? 'rgba(239,68,68,0.1)' : 'rgba(16,185,129,0.1)',
                    borderRadius: '8px', padding: '3px 8px', marginBottom: '0.4rem', display: 'inline-block'
                  }}>
                    {benchDays > 14 ? '⚠️' : '🕒'} {benchDays}d on bench
                  </div>
                )}

                <div className="bench-skills">
                  {(e.skills || []).map(s => (
                    <span key={s} className="skill-tag">{s}</span>
                  ))}
                </div>

                <div className="bench-stats">
                  <div className="bench-stat-item">
                    <div className="bench-stat-val" style={{ color: 'var(--accent4)' }}>
                      {(e.reputation || 0).toFixed(1)}★
                    </div>
                    <div className="bench-stat-lbl">Rating</div>
                  </div>
                  <div className="bench-stat-item">
                    <div className="bench-stat-val">{e.workload}/{e.max_workload}</div>
                    <div className="bench-stat-lbl">Load</div>
                  </div>
                  <div className="bench-stat-item">
                    <div className="bench-stat-val"
                      style={{ color: loadPct > 70 ? 'var(--accent5)' : 'var(--accent3)' }}>
                      {loadPct}%
                    </div>
                    <div className="bench-stat-lbl">Capacity</div>
                  </div>
                </div>

                {/* HR / Admin allocation controls */}
                {(user?.role === 'hr' || user?.role === 'admin') && (
                  <div style={{ marginTop: '0.75rem', borderTop: '1px solid var(--border)', paddingTop: '0.6rem', display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    <button className="small-btn" style={{ width: '100%', fontSize: '11px', background: 'linear-gradient(135deg, var(--accent), var(--accent2))', color: '#fff', border: 'none' }}
                      onClick={() => handleGenerateResume(e.id, e.name)}>
                      📄 Generate AI Resume
                    </button>
                    {e.assigned_project ? (
                      <button className="small-btn" style={{ width: '100%', fontSize: '11px' }}
                        onClick={() => handleAssignProject(e.id, '')}>
                        🔓 Release from Project
                      </button>
                    ) : isEditing ? (
                      <div style={{ display: 'flex', gap: '4px' }}>
                        <input
                          className="form-input"
                          placeholder="Project name…"
                          value={projectInput[e.id] || ''}
                          onChange={(ev) => setProjectInput(prev => ({ ...prev, [e.id]: ev.target.value }))}
                          style={{ fontSize: '11px', padding: '4px 8px' }}
                        />
                        <button className="small-btn primary" style={{ fontSize: '10px', padding: '4px 6px' }}
                          disabled={!(projectInput[e.id] || '').trim()}
                          onClick={() => handleAssignProject(e.id, projectInput[e.id])}>✓</button>
                        <button className="small-btn" style={{ fontSize: '10px', padding: '4px 6px' }}
                          onClick={() => setEditingProject(null)}>✕</button>
                      </div>
                    ) : (
                      <button className="small-btn primary" style={{ width: '100%', fontSize: '11px' }}
                        onClick={() => setEditingProject(e.id)}>
                        📋 Assign to Project
                      </button>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {!loading && filtered.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '2rem', marginTop: '1rem' }}>
          <div className="small muted">No experts match your search.</div>
        </div>
      )}

      {/* AI Resume Modal */}
      {resumeModal.isOpen && (
        <div id="auth-screen" style={{ background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(4px)' }}>
          <div className="auth-box" style={{ maxWidth: '600px', width: '100%', position: 'relative' }}>
            <button
              onClick={() => setResumeModal({ isOpen: false, data: null, loading: false, expertName: '' })}
              style={{ position: 'absolute', top: '20px', right: '20px', background: 'none', border: 'none', fontSize: '1.2rem', cursor: 'pointer', color: 'var(--text3)' }}
            >
              ✕
            </button>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '1.5rem', borderBottom: '1px solid var(--border)', paddingBottom: '1rem' }}>
              <span style={{ fontSize: '2rem' }}>🤖</span>
              <div>
                <div className="auth-title" style={{ marginBottom: '2px' }}>AI Scraped Profile</div>
                <div style={{ fontSize: '12px', color: 'var(--text3)' }}>{resumeModal.expertName}</div>
              </div>
            </div>

            {resumeModal.loading ? (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text3)' }}>
                Scraping resolved queries and synthesizing resume bullets...
              </div>
            ) : resumeModal.data ? (
              <div>
                <div style={{ padding: '12px', background: 'rgba(99,131,255,0.08)', borderRadius: '10px', fontSize: '13px', lineHeight: '1.6', color: 'var(--text2)', marginBottom: '1rem', borderLeft: '3px solid var(--accent)' }}>
                  {resumeModal.data.summary}
                </div>
                <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--accent3)', textTransform: 'uppercase', marginBottom: '8px' }}>Highlights</div>
                <ul style={{ margin: 0, paddingLeft: '1.2rem', color: 'var(--text)', fontSize: '13px', lineHeight: '1.6', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {resumeModal.data.bullets.map((b, i) => (
                    <li key={i}>{b}</li>
                  ))}
                </ul>
              </div>
            ) : (
              <div style={{ textAlign: 'center', color: 'var(--accent5)' }}>Failed to generate resume.</div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default BenchPool;
