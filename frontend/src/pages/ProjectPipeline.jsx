import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const STATUS_STYLE = {
  upcoming: { color: 'var(--accent)', bg: 'rgba(99,131,255,0.12)', label: 'Upcoming' },
  active:   { color: 'var(--accent3)', bg: 'rgba(16,185,129,0.12)', label: 'Active' },
  closed:   { color: 'var(--text3)', bg: 'rgba(100,116,139,0.12)', label: 'Closed' },
};

const ProjectPipeline = ({ user }) => {
  const [projects, setProjects]         = useState([]);
  const [experts, setExperts]           = useState([]);
  const [matchResult, setMatchResult]   = useState(null);
  const [matchLoading, setMatchLoading] = useState(null);
  const [loading, setLoading]           = useState(true);
  const [showForm, setShowForm]         = useState(false);
  const [form, setForm]                 = useState({ name: '', client: '', start_date: '', end_date: '', skills_required: '', status: 'upcoming' });
  const [saving, setSaving]             = useState(false);
  const isHR = user?.role === 'hr' || user?.role === 'admin';

  const fetchProjects = async () => {
    const res = await authFetch('/projects', {}, user?.token);
    if (res.ok) setProjects(await res.json());
    setLoading(false);
  };

  const fetchExperts = async () => {
    const res = await authFetch('/experts/status', {}, user?.token);
    if (res.ok) setExperts(await res.json());
  };

  useEffect(() => {
    fetchProjects();
    fetchExperts();
  }, [user]);

  const handleCreate = async () => {
    setSaving(true);
    const skills = form.skills_required.split(',').map(s => s.trim()).filter(Boolean);
    await authFetch('/projects', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...form, skills_required: skills }),
    }, user?.token);
    setShowForm(false);
    setForm({ name: '', client: '', start_date: '', end_date: '', skills_required: '', status: 'upcoming' });
    await fetchProjects();
    setSaving(false);
  };

  const handleMatch = async (projectId) => {
    setMatchLoading(projectId);
    const res = await authFetch(`/projects/${projectId}/match`, {}, user?.token);
    if (res.ok) setMatchResult(await res.json());
    setMatchLoading(null);
  };

  const handleAssign = async (projectId, expertId) => {
    await authFetch(`/projects/${projectId}/assign`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expert_id: expertId }),
    }, user?.token);
    setMatchResult(null);
    await fetchProjects();
  };

  return (
    <div>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div className="page-title">Project Pipeline</div>
          <div className="page-sub">Upcoming &amp; active projects — match bench experts before the scramble</div>
        </div>
        {isHR && !showForm && (
          <button className="small-btn primary" onClick={() => setShowForm(true)}>+ New Project</button>
        )}
      </div>

      {/* Create Project Form */}
      {showForm && (
        <div className="card" style={{ marginBottom: '1.5rem', border: '1px solid var(--accent)' }}>
          <div className="card-title" style={{ marginBottom: '1rem' }}>New Project</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            {[
              { label: 'Project Name', key: 'name', placeholder: 'e.g. Project Atlas' },
              { label: 'Client', key: 'client', placeholder: 'e.g. Infosys Banking' },
              { label: 'Start Date', key: 'start_date', placeholder: 'YYYY-MM-DD' },
              { label: 'End Date', key: 'end_date', placeholder: 'YYYY-MM-DD' },
            ].map(f => (
              <div key={f.key}>
                <label className="small muted">{f.label}</label>
                <input className="form-input" placeholder={f.placeholder} value={form[f.key]}
                  onChange={e => setForm(p => ({ ...p, [f.key]: e.target.value }))} />
              </div>
            ))}
            <div style={{ gridColumn: '1 / -1' }}>
              <label className="small muted">Skills Required (comma-separated)</label>
              <input className="form-input" placeholder="e.g. React, TypeScript, AWS"
                value={form.skills_required}
                onChange={e => setForm(p => ({ ...p, skills_required: e.target.value }))} />
            </div>
          </div>
          <div style={{ display: 'flex', gap: '8px', marginTop: '1rem' }}>
            <button className="small-btn primary" onClick={handleCreate} disabled={saving || !form.name}>
              {saving ? 'Creating…' : 'Create Project'}
            </button>
            <button className="small-btn" onClick={() => setShowForm(false)}>Cancel</button>
          </div>
        </div>
      )}

      {/* Stats bar */}
      {!loading && (
        <div className="stats-row" style={{ marginBottom: '1.5rem' }}>
          {[
            { label: 'TOTAL PROJECTS', val: projects.length, color: 'var(--accent)' },
            { label: 'UPCOMING', val: projects.filter(p => p.status === 'upcoming').length, color: 'var(--accent4)' },
            { label: 'ACTIVE', val: projects.filter(p => p.status === 'active').length, color: 'var(--accent3)' },
            { label: 'EXPERTS DEPLOYED', val: projects.filter(p => p.assigned_expert).length, color: 'var(--accent2)' },
          ].map(s => (
            <div key={s.label} className="stat-card">
              <div className="stat-label">{s.label}</div>
              <div className="stat-value" style={{ color: s.color }}>{s.val}</div>
            </div>
          ))}
        </div>
      )}

      {loading && <div className="small muted" style={{ padding: '2rem' }}>Loading pipeline…</div>}

      {!loading && projects.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🏗️</div>
          <div className="page-sub">No projects in the pipeline. Add your first project.</div>
        </div>
      )}

      {/* Project cards */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {projects.map(p => {
          const st = STATUS_STYLE[p.status] || STATUS_STYLE.upcoming;
          const skills = Array.isArray(p.skills_required) ? p.skills_required : [];
          const assignedExpert = experts.find(e => e.id === p.assigned_expert);
          return (
            <div key={p.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '1rem', marginBottom: '4px' }}>{p.name}</div>
                  <div className="small muted">{p.client} · {p.start_date} → {p.end_date}</div>
                </div>
                <span style={{ padding: '4px 12px', background: st.bg, color: st.color, borderRadius: '20px', fontSize: '11px', fontWeight: 600, whiteSpace: 'nowrap' }}>
                  {st.label}
                </span>
              </div>

              <div style={{ marginTop: '0.75rem', display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                {skills.map(s => <span key={s} className="skill-tag">{s}</span>)}
              </div>

              {assignedExpert && (
                <div style={{ marginTop: '0.75rem', padding: '8px 12px', background: 'rgba(16,185,129,0.08)', borderRadius: '8px', fontSize: '12px', color: 'var(--accent3)' }}>
                  ✅ Assigned: <strong>{assignedExpert.name}</strong>
                </div>
              )}

              {isHR && p.status !== 'closed' && (
                <div style={{ marginTop: '0.75rem', display: 'flex', gap: '8px' }}>
                  <button className="small-btn primary"
                    onClick={() => handleMatch(p.id)}
                    disabled={matchLoading === p.id}>
                    {matchLoading === p.id ? 'Matching…' : '🤖 AI Match Experts'}
                  </button>
                </div>
              )}

              {/* AI Match Panel */}
              {matchResult?.project?.id === p.id && (
                <div style={{ marginTop: '1rem', padding: '1rem', background: 'var(--bg2)', borderRadius: '10px' }}>
                  <div style={{ fontWeight: 600, marginBottom: '0.75rem', fontSize: '13px' }}>🤖 AI-Ranked Experts for this Project</div>
                  {matchResult.ranked_experts.length === 0 && (
                    <div className="small muted">No available online experts match these skills right now.</div>
                  )}
                  {matchResult.ranked_experts.slice(0, 4).map((e, i) => (
                    <div key={e.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '13px' }}>{i + 1}. {e.name}</div>
                        <div className="small muted">{e.skill_overlap} skill matches · Rep: {(e.reputation || 0).toFixed(1)}★</div>
                      </div>
                      <button className="small-btn primary" style={{ fontSize: '11px' }}
                        onClick={() => handleAssign(p.id, e.id)}>
                        Assign
                      </button>
                    </div>
                  ))}
                  <button className="small-btn" style={{ marginTop: '8px', fontSize: '11px' }}
                    onClick={() => setMatchResult(null)}>Close</button>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default ProjectPipeline;
