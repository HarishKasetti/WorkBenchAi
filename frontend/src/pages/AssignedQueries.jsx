import React, { useState, useEffect } from 'react';

const AssignedQueries = ({ onNavigate }) => {
  const [queries, setQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [toasts, setToasts] = useState([]);

  // Mock logged in user - in real app this would come from auth context
  const currentUser = { id: 'EMP-007', name: 'Priya Sharma' };

  // Fetch expert status with online indicator
  const [expertStatuses, setExpertStatuses] = useState({});
  
  useEffect(() => {
    fetchAssignedQueries();
    fetchExpertStatuses();
    // Poll for status updates every 10 seconds
    const interval = setInterval(() => {
      fetchExpertStatuses();
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  const fetchExpertStatuses = async () => {
    try {
      const response = await fetch('http://localhost:8000/experts/status');
      if (response.ok) {
        const data = await response.json();
        const statusMap = {};
        data.forEach(expert => {
          statusMap[expert.id] = expert.is_online;
        });
        setExpertStatuses(statusMap);
      }
    } catch (e) {
      console.error('Failed to fetch expert statuses:', e);
    }
  };

  const fetchAssignedQueries = async () => {
    try {
      const response = await fetch(`http://localhost:8000/queries/${currentUser.id}?role=bench`);
      if (response.ok) {
        const data = await response.json();
        setQueries(data);
      }
    } catch (e) {
      console.error('Failed to fetch queries:', e);
    }
    setLoading(false);
  };

  const showToast = (msg) => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, msg }]);
    setTimeout(() => setToasts(prev => prev.filter(t => t.id !== id)), 3000);
  };

  const statusClass = (s = '') => {
    const v = s.toLowerCase();
    if (v.includes('resolv')) return 'status-resolved';
    if (v.includes('escalat')) return 'status-escalated';
    if (v.includes('pending') || v.includes('ai') || v.includes('session') || v.includes('assign')) return 'status-pending';
    return 'status-assigned';
  };

  const priorityColor = {
    high: 'var(--accent5)',
    med: 'var(--accent4)',
    medium: 'var(--accent4)',
    low: 'var(--accent3)',
  };

  const typeLabel = {
    tech: 'Technical',
    mental: 'Wellness',
    training: 'Training',
  };

  // AI Analysis Card Component
  const AIAnalysisCard = ({ analysis }) => {
    if (!analysis) return null;
    
    return (
      <div style={{marginTop:'1rem', padding:'1.25rem', background:'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)', borderRadius:'14px', border:'1px solid #334155', color:'#f8fafc'}}>
        <div style={{display:'flex', alignItems:'center', gap:'10px', marginBottom:'1rem', paddingBottom:'0.75rem', borderBottom:'1px solid #334155'}}>
          <span style={{fontSize:'1.25rem'}}>🤖</span>
          <span style={{fontSize:'0.9rem', fontWeight:'700', color:'#f8fafc'}}>AI Intelligence Report</span>
          <span style={{marginLeft:'auto', padding:'4px 10px', borderRadius:'12px', background: analysis.priority === 'high' ? 'rgba(239,68,68,0.3)' : analysis.priority === 'med' || analysis.priority === 'medium' ? 'rgba(245,158,11,0.3)' : 'rgba(16,185,129,0.3)', color: analysis.priority === 'high' ? '#fca5a5' : analysis.priority === 'med' || analysis.priority === 'medium' ? '#fcd34d' : '#6ee7b7', fontSize:'0.7rem', fontWeight:'700', textTransform:'uppercase'}}>
            {analysis.priority} Priority
          </span>
        </div>
        
        <div style={{display:'grid', gap:'0.75rem'}}>
          <div style={{display:'flex', alignItems:'center', gap:'10px'}}>
            <span style={{fontSize:'1rem'}}>📊</span>
            <div style={{flex:1}}>
              <span style={{fontSize:'0.7rem', color:'#94a3b8', textTransform:'uppercase'}}>Classification: </span>
              <span style={{fontSize:'0.85rem', fontWeight:'600', textTransform:'capitalize'}}>{typeLabel[analysis.type] || analysis.type}</span>
            </div>
          </div>
          
          <div style={{display:'flex', alignItems:'center', gap:'10px'}}>
            <span style={{fontSize:'1rem'}}>💭</span>
            <div style={{flex:1}}>
              <span style={{fontSize:'0.7rem', color:'#94a3b8', textTransform:'uppercase'}}>Sentiment: </span>
              <span style={{fontSize:'0.85rem', fontWeight:'600', textTransform:'capitalize'}}>{analysis.sentiment}</span>
            </div>
          </div>
          
          <div>
            <div style={{display:'flex', alignItems:'center', gap:'10px', marginBottom:'0.5rem'}}>
              <span style={{fontSize:'1rem'}}>🎯</span>
              <span style={{fontSize:'0.7rem', color:'#94a3b8', textTransform:'uppercase'}}>Required Skills</span>
            </div>
            <div style={{display:'flex', gap:'6px', flexWrap:'wrap', marginLeft:'1.75rem'}}>
              {analysis.suggested_skills && analysis.suggested_skills.length > 0 ? analysis.suggested_skills.map((skill, idx) => (
                <span key={idx} style={{background:'linear-gradient(135deg, #059669, #10b981)', color:'#fff', padding:'4px 10px', borderRadius:'12px', fontSize:'0.75rem', fontWeight:'600'}}>{skill}</span>
              )) : (
                <span style={{color:'#64748b', fontSize:'0.8rem'}}>General support</span>
              )}
            </div>
          </div>
          
          <div style={{marginTop:'0.5rem', padding:'0.75rem', background:'rgba(99,102,241,0.1)', borderRadius:'10px', borderLeft:'3px solid #6366f1'}}>
            <div style={{fontSize:'0.75rem', color:'#818cf8', fontWeight:'600', marginBottom:'0.25rem'}}>💡 Why this was assigned to you</div>
            <div style={{fontSize:'0.8rem', color:'#cbd5e1'}}>
              This query matches your expertise in <strong>{analysis.suggested_skills?.[0] || 'relevant areas'}</strong>. 
              The AI determined you are the best available expert based on skill match and current workload.
            </div>
          </div>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div style={{padding:'2rem', textAlign:'center', color:'#64748b'}}>
        <div style={{fontSize:'2rem', marginBottom:'1rem'}}>⏳</div>
        Loading your assigned queries...
      </div>
    );
  }

  const activeCount = queries.filter(q => !q.status?.toLowerCase().includes('resolv')).length;
  const pendingCount = queries.filter(q => q.status?.toLowerCase().includes('pending')).length;

  // Sort queries by priority (high → med → low) and creation time
  const priorityOrder = { 'high': 0, 'med': 1, 'medium': 1, 'low': 2 };
  const sortedQueries = [...queries].sort((a, b) => {
    const pA = priorityOrder[a.priority?.toLowerCase() || a.ai_analysis?.priority?.toLowerCase()] || 2;
    const pB = priorityOrder[b.priority?.toLowerCase() || b.ai_analysis?.priority?.toLowerCase()] || 2;
    if (pA !== pB) return pA - pB;
    return new Date(b.created_at) - new Date(a.created_at);
  });

  // Check for stale queries (approaching auto-escalation)
  const getHoursSince = (timestamp) => {
    if (!timestamp) return 0;
    const hours = (new Date() - new Date(timestamp)) / (1000 * 60 * 60);
    return hours;
  };

  return (
    <div>
      <div className="page-header">
        <div className="page-title">
          Assigned Queries
          {/* Online status indicator for current user */}
          <span style={{marginLeft:'12px', fontSize:'14px', fontWeight:'normal'}}>
            <span style={{
              display:'inline-block', width:'10px', height:'10px', borderRadius:'50%',
              background: expertStatuses[currentUser.id] ? '#22c55e' : '#6b7280',
              marginRight:'6px'
            }}></span>
            {expertStatuses[currentUser.id] ? '🟢 Online' : '⚫ Offline'}
          </span>
        </div>
        <div className="page-sub">
          Priority queue · High priority queries at top · Auto-escalates after 24h
        </div>
      </div>

      {activeCount > 0 && (
        <div className="alert-banner alert-warn">
          ⚠️ Workload alert: You have {activeCount} active queries. System recommends max 10.
        </div>
      )}

      {queries.length === 0 ? (
        <div style={{textAlign:'center', padding:'3rem 2rem', background:'#f8fafc', borderRadius:'16px', border:'2px dashed #e2e8f0'}}>
          <div style={{fontSize:'3rem', marginBottom:'1rem'}}>📭</div>
          <div style={{fontSize:'1.1rem', fontWeight:'600', color:'#334155', marginBottom:'0.5rem'}}>No assigned queries</div>
          <div style={{color:'#64748b'}}>When queries are matched to your skills, they will appear here.</div>
        </div>
      ) : (
        sortedQueries.map(q => {
          const hoursSince = getHoursSince(q.created_at);
          const isStale = hoursSince > 20; // Warning at 20h
          const isCritical = hoursSince > 23; // Critical at 23h
          
          return (
            <div key={q.id} className="query-item" style={{
              marginBottom:'1.5rem',
              borderLeft: (q.priority === 'high' || q.ai_analysis?.priority === 'high') ? '4px solid var(--accent5)' : 
                         (q.priority === 'med' || q.ai_analysis?.priority === 'med' || q.ai_analysis?.priority === 'medium') ? '4px solid var(--accent4)' : 
                         '4px solid var(--accent3)'
            }}>
              {/* Auto-escalation warning */}
              {(isStale || isCritical) && q.status?.toUpperCase() !== 'RESOLVED' && (
                <div style={{
                  padding:'8px 12px', marginBottom:'10px', borderRadius:'6px',
                  background: isCritical ? 'rgba(239,68,68,0.15)' : 'rgba(245,158,11,0.15)',
                  color: isCritical ? '#dc2626' : '#d97706',
                  fontSize:'0.85rem', fontWeight:'600'
                }}>
                  {isCritical ? '⏰ CRITICAL: Auto-escalating to Tier 3 in < 1 hour!' : 
                   `⏰ WARNING: Auto-escalation in ${Math.round(24 - hoursSince)}h`}
                </div>
              )}

              <div className="query-header">
                <div className={`query-type-dot dot-${q.type}`} style={{background: q.type === 'tech' ? '#3b82f6' : q.type === 'mental' ? '#ec4899' : '#f59e0b'}} />
                <div className="query-title">
                  {q.title}
                  {/* Priority badge */}
                  <span style={{
                    marginLeft:'8px', padding:'2px 8px', borderRadius:'4px', fontSize:'10px',
                    background: priorityColor[q.priority?.toLowerCase()] || priorityColor[q.ai_analysis?.priority?.toLowerCase()],
                    color:'#fff', fontWeight:'bold'
                  }}>
                    {(q.priority || q.ai_analysis?.priority || 'low').toUpperCase()}
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <span className={`status-badge ${statusClass(q.status)}`}>{q.status}</span>
                </div>
              </div>

              <div className="query-body">{q.description}</div>

              {q.ai_analysis && <AIAnalysisCard analysis={q.ai_analysis} />}

              <div className="query-footer">
                <span className="query-time mono">
                  {q.id} · {new Date(q.created_at).toLocaleString()}
                  {hoursSince > 0 && (
                    <span style={{marginLeft:'8px', color: hoursSince > 20 ? 'var(--accent5)' : 'var(--text3)'}}>
                      ({Math.round(hoursSince)}h ago)
                    </span>
                  )}
                </span>
                <div style={{ display: 'flex', gap: '8px' }}>
                  {q.status?.toUpperCase() !== 'RESOLVED' && (
                    <>
                      <button className="small-btn primary" onClick={() => onNavigate('chat', { queryId: q.id })}>
                        💬 Open Chat
                      </button>
                      <button className="small-btn" onClick={() => showToast('✅ Query marked as resolved!')}>
                        ✓ Resolve
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          );
        })
      )}

      <div className="card" style={{ marginTop: '2rem' }}>
        <div className="card-title">My Workload Today</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Capacity Used</span>
              <span className="small mono">{activeCount}/10 queries</span>
            </div>
            <div className="prog-bar-wrap">
              <div className="prog-bar" style={{ width: `${Math.min(activeCount * 10, 100)}%`, background: activeCount > 8 ? 'var(--accent5)' : activeCount > 5 ? 'var(--accent4)' : 'var(--accent3)' }} />
            </div>
          </div>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Pending Acceptance</span>
              <span className="small mono">{pendingCount} queries</span>
            </div>
            <div className="prog-bar-wrap">
              <div className="prog-bar" style={{ width: `${Math.min(pendingCount * 20, 100)}%`, background: 'var(--accent5)' }} />
            </div>
          </div>
        </div>
      </div>

      {toasts.map(t => (
        <div key={t.id} className="toast show" style={{ opacity: 1 }}>{t.msg}</div>
      ))}
    </div>
  );
};

export default AssignedQueries;
