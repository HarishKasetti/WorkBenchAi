import React, { useState, useEffect } from 'react';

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

  useEffect(() => {
    const fetchQueries = async () => {
      try {
        const id = user?.id || 'EMP-001';
        const res = await fetch(`http://localhost:8000/queries/${id}?role=employee`);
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
      {!loading && filtered.map(q => (
        <div key={q.id} className="query-item">
          <div className="query-header">
            <div className={`query-type-dot dot-${q.type || 'tech'}`} />
            <div className="query-title">
              {q.title}
              {q.assigned_to && <span style={{ color: 'var(--text3)', fontWeight: 400 }}> → {q.assigned_to}</span>}
            </div>
            <span className={`status-badge ${statusClass(q.status)}`}>{q.status || 'PENDING'}</span>
          </div>

          <div className="query-body">{q.description}</div>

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
      ))}
    </div>
  );
};

export default MyQueries;
