import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const statusClass = (s = '') => {
  const v = s.toLowerCase();
  if (v.includes('resolv')) return 'status-resolved';
  if (v.includes('escalat')) return 'status-escalated';
  if (v.includes('pending') || v.includes('ai') || v.includes('match')) return 'status-pending';
  return 'status-assigned';
};

const TABS = [
  { label: 'All', filter: 'all' },
  { label: 'Pending', filter: 'pending' },
  { label: 'Active', filter: 'assigned' },
  { label: 'Resolved', filter: 'resolved' },
  { label: 'Escalated', filter: 'escalated' },
];

const MyQueries = ({ user, onNavigate }) => {
  const [activeTab, setActiveTab] = useState('all');
  const [queries, setQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [ratingLoading, setRatingLoading] = useState(null);

  useEffect(() => {
    const fetchQueries = async () => {
      try {
        const id = user?.id || 'EMP-001';
        const res = await authFetch(`/queries/${id}?role=employee`, {}, user?.token);
        const data = await res.json();
        setQueries(Array.isArray(data) ? data : []);
      } catch (e) {
        console.error('Failed to fetch queries:', e);
        setQueries([]);
      } finally {
        setLoading(false);
      }
    };
    fetchQueries();
  }, [user]);

  const handleRate = async (queryId, ratingValue) => {
    setRatingLoading(queryId);
    try {
      const res = await authFetch(`/queries/${queryId}/rate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rating: ratingValue }),
      }, user?.token);
      if (res.ok) {
        setQueries(prev => prev.map(q => q.id === queryId ? { ...q, rating: ratingValue } : q));
      }
    } catch (e) {
      console.error('Failed to submit rating:', e);
    }
    setRatingLoading(null);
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

  const getAssignedToName = (query) => {
    if (query.assigned_to) {
      // Would fetch expert name from backend in real app
      return query.assigned_to;
    }
    return null;
  };

  const canChat = (query) => {
    return query.assigned_to && !query.status?.toLowerCase().includes('resolv');
  };

  const filtered = queries.filter(q => {
    if (activeTab === 'all') return true;
    const v = q.status?.toLowerCase() || '';
    if (activeTab === 'pending') return v.includes('pending') || v.includes('ai') || v.includes('match');
    if (activeTab === 'assigned') return v.includes('assigned');
    if (activeTab === 'resolved') return v.includes('resolv');
    if (activeTab === 'escalated') return v.includes('escalat');
    return true;
  });

  const counts = {
    all: queries.length,
    pending: queries.filter(q => { const v = q.status?.toLowerCase() || ''; return v.includes('pending') || v.includes('ai') || v.includes('match'); }).length,
    assigned: queries.filter(q => q.status?.toLowerCase().includes('assigned')).length,
    resolved: queries.filter(q => q.status?.toLowerCase().includes('resolv')).length,
    escalated: queries.filter(q => q.status?.toLowerCase().includes('escalat')).length,
  };

  return (
    <div>
      <div className="page-header flex-between">
        <div>
          <div className="page-title">My Queries</div>
          <div className="page-sub">Track and manage your submitted queries</div>
        </div>
        <button className="btn-submit" onClick={() => onNavigate('raise-query')}>+ New Query</button>
      </div>

      {/* Tabs */}
      <div className="tabs">
        {TABS.map(t => (
          <div
            key={t.filter}
            className={`tab ${activeTab === t.filter ? 'active' : ''}`}
            onClick={() => setActiveTab(t.filter)}
          >
            {t.label} ({counts[t.filter]})
          </div>
        ))}
      </div>

      {/* Query list */}
      {loading && <div className="card" style={{ textAlign: 'center', padding: '2rem' }}><div className="small muted">Loading queries...</div></div>}
      {!loading && filtered.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '2rem' }}>
          <div className="small muted">No queries in this category yet.</div>
        </div>
      )}
      {!loading && filtered.map(q => {
        // Issue 6: For anonymous/mental queries, show protected title in list
        const isSensitive = q.anonymous || q.type === 'mental';
        const displayTitle = isSensitive ? '🔐 Confidential (Anonymous) Query' : q.title;
        const displayDesc  = isSensitive ? 'Your identity is fully protected. Only you and the assigned expert can see this content.' : q.description;

        return (
        <div key={q.id} className="query-item">
          <div className="query-header">
            <div className={`query-type-dot dot-${q.type || 'tech'}`} />
            <div className="query-title">
              {displayTitle}
              {q.assigned_to && !isSensitive && <span style={{ color: 'var(--text3)', fontWeight: 400 }}> → {q.assigned_to}</span>}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              {/* RAG proof badge */}
              {q.resolved_by === 'RAG' && (
                <span title={`Similarity distance: ${q.similarity_score} (< 1.0 threshold)`} style={{
                  display: 'inline-flex', alignItems: 'center', gap: '4px',
                  padding: '3px 10px', borderRadius: '12px', fontSize: '11px', fontWeight: '700',
                  background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                  color: '#fff', cursor: 'help', letterSpacing: '0.3px'
                }}>
                  ⚡ RAG · dist {q.similarity_score}
                </span>
              )}
              <span className={`status-badge ${statusClass(q.status)}`}>{q.status || 'PENDING'}</span>
            </div>
          </div>

          <div className="query-body">{displayDesc}</div>

          {/* RAG resolution proof panel */}
          {q.resolved_by === 'RAG' && q.resolution && (
            <div style={{
              margin: '0.75rem 0 0', padding: '1rem 1.25rem',
              background: 'linear-gradient(135deg, rgba(99,102,241,0.12) 0%, rgba(139,92,246,0.08) 100%)',
              border: '1px solid rgba(99,102,241,0.35)', borderRadius: '12px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '0.5rem' }}>
                <span style={{ fontSize: '1rem' }}>🧠</span>
                <span style={{ fontSize: '0.8rem', fontWeight: '700', color: '#818cf8', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                  Auto-Resolved by RAG Knowledge Base
                </span>
                <span style={{
                  marginLeft: 'auto', padding: '2px 8px', borderRadius: '8px',
                  background: 'rgba(99,102,241,0.2)', color: '#a5b4fc',
                  fontSize: '0.7rem', fontWeight: '700', fontFamily: 'monospace'
                }}>
                  similarity distance: {q.similarity_score} &lt; 1.0 ✓
                </span>
              </div>
              <div style={{ fontSize: '0.85rem', color: '#cbd5e1', lineHeight: '1.5' }}>
                {q.resolution}
              </div>
              <div style={{ marginTop: '0.6rem', fontSize: '0.75rem', color: '#64748b' }}>
                ✅ The RAG system found a matching past resolution with a cosine distance of <strong style={{ color: '#818cf8' }}>{q.similarity_score}</strong>,
                which is below the 1.0 threshold — confirming this response was served from the knowledge base, not a bench expert.
              </div>
            </div>
          )}

          {/* Rating Prompt for Resolved Queries */}
          {q.status?.toLowerCase().includes('resolv') && q.assigned_to && !q.rating && (
            <div style={{ margin: '0.75rem 0 0', padding: '1rem', background: 'rgba(16,185,129,0.08)', borderRadius: '12px', border: '1px solid rgba(16,185,129,0.2)' }}>
              <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--accent3)', marginBottom: '8px' }}>
                How was your experience with {q.assigned_to}?
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                {ratingLoading === q.id ? (
                  <span className="small muted">Submitting rating...</span>
                ) : (
                  [1, 2, 3, 4, 5].map(star => (
                    <button key={star} onClick={() => handleRate(q.id, star)} style={{ background: 'none', border: 'none', fontSize: '1.2rem', cursor: 'pointer', padding: 0, transition: 'transform 0.2s' }} onMouseEnter={e => e.target.style.transform = 'scale(1.2)'} onMouseLeave={e => e.target.style.transform = 'scale(1)'}>
                      ⭐
                    </button>
                  ))
                )}
              </div>
            </div>
          )}

          {q.rating && (
            <div style={{ marginTop: '0.75rem', padding: '8px 12px', background: 'var(--bg2)', borderRadius: '8px', fontSize: '12px', color: 'var(--text2)' }}>
              You rated this {q.rating} ⭐ — <span className="muted">thanks for the feedback!</span>
            </div>
          )}

          <div className="query-footer">
            <span className="query-time mono">{formatDate(q.created_at)}</span>
            <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
              <span className="enc-lock">{q.anonymous ? '🔐 anonymous' : '🔐 encrypted'}</span>
              {canChat(q) && (
                <button className="small-btn primary" onClick={() => onNavigate('chat', { queryId: q.id })}>
                  Open Chat
                </button>
              )}
            </div>
          </div>
        </div>
        );
      })}
    </div>
  );
};

export default MyQueries;
