import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const statusClass = (s = '') => {
  const v = s.toLowerCase();
  if (v.includes('resolv')) return 'status-resolved';
  if (v.includes('escalat')) return 'status-escalated';
  if (v.includes('pending') || v.includes('ai')) return 'status-pending';
  return 'status-assigned';
};

const Escalations = ({ user }) => {
  const [escalatedQueries, setEscalatedQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [assignInput, setAssignInput] = useState({});

  useEffect(() => {
    const fetchEscalated = async () => {
      try {
        // Fix — use the real authenticated user id+role instead of hardcoded HR-001
        const res = await authFetch(`/queries/${user?.id}?role=${user?.role}`, {}, user?.token);
        const data = await res.json();
        const escalated = Array.isArray(data)
          ? data.filter(q => q.status?.toUpperCase().includes('ESCALAT'))
          : [];
        setEscalatedQueries(escalated);
      } catch (e) {
        console.error('Failed to fetch escalated queries:', e);
        setEscalatedQueries([]);
      } finally {
        setLoading(false);
      }
    };

    fetchEscalated();
  }, [user]);

  const handleAssignOwner = async (queryId, ownerId) => {
    try {
      const res = await authFetch(`/queries/${queryId}/escalation-owner`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ owner_id: ownerId })
      }, user?.token);
      if (res.ok) {
        const updated = await res.json();
        setEscalatedQueries(prev => prev.map(q => q.id === queryId ? updated : q));
        setAssignInput(prev => ({ ...prev, [queryId]: '' }));
      }
    } catch (e) {
      console.error('Failed to assign owner', e);
    }
  };

  const formatDate = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);
    
    if (hours < 1) return 'Just now';
    if (hours < 24) return `${hours}h ago`;
    if (days < 7) return `${days}d ago`;
    return date.toLocaleDateString();
  };

  const getRequiredSkills = (query) => {
    const ai = query.ai_analysis || {};
    return ai.suggested_skills?.join(', ') || 'Unknown';
  };

  return (
    <div className="page active" id="page-escalations">
      <div className="page-header">
        <div className="page-title">Escalations</div>
        <div className="page-sub">Queries escalated beyond bench employee capability</div>
      </div>

      {loading && (
        <div className="card" style={{textAlign:'center', padding:'2rem'}}>
          <div className="small muted">Loading escalated queries...</div>
        </div>
      )}

      {!loading && escalatedQueries.length === 0 && (
        <div className="card" style={{textAlign:'center', padding:'2rem'}}>
          <div style={{fontSize:'3rem', marginBottom:'1rem'}}>🎉</div>
          <div className="page-title" style={{fontSize:'1.2rem'}}>No Escalations!</div>
          <div className="small muted">All queries are being handled within the bench pool.</div>
        </div>
      )}

      {!loading && escalatedQueries.map(q => (
        <div key={q.id} className="query-item">
          <div className="query-header">
            <div className={`query-type-dot dot-${q.type || 'tech'}`}></div>
            <div className="query-title">{q.title}</div>
            <span className="status-badge status-escalated" style={{background:'rgba(248,113,113,0.15)',color:'var(--accent5)'}}>TIER 3 ESCALATED</span>
          </div>
          <div className="query-body">
            {q.description}
            <div style={{marginTop:'0.5rem', fontSize:'0.85rem', color:'var(--accent5)'}}>
              🔴 Required Skills: {getRequiredSkills(q)}
            </div>
            {q.escalation_owner && (
              <div style={{marginTop:'0.5rem', fontSize:'0.85rem', color:'var(--accent3)'}}>
                ✅ Owner assigned: <strong>{q.escalation_owner}</strong>
              </div>
            )}
          </div>
          <div className="query-footer">
            <span className="query-time mono">{formatDate(q.created_at)} · {q.id}</span>
            {!q.escalation_owner ? (
              <div style={{display:'flex',gap:'8px'}}>
                <input className="form-input" placeholder="Owner ID/Name..." value={assignInput[q.id] || ''} onChange={e => setAssignInput(p => ({ ...p, [q.id]: e.target.value }))} style={{ fontSize: '11px', padding: '4px 8px', minHeight: 'unset', width: '120px' }} />
                <button className="small-btn primary" onClick={() => handleAssignOwner(q.id, assignInput[q.id])} disabled={!assignInput[q.id]}>Assign Owner</button>
              </div>
            ) : (
              <button className="small-btn" onClick={() => handleAssignOwner(q.id, '')}>Unassign</button>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default Escalations;
