import React, { useState, useEffect } from 'react';

const statusClass = (s = '') => {
  const v = s.toLowerCase();
  if (v.includes('resolv')) return 'status-resolved';
  if (v.includes('escalat')) return 'status-escalated';
  if (v.includes('pending') || v.includes('ai')) return 'status-pending';
  return 'status-assigned';
};

const BenchDashboard = ({ user, onNavigate }) => {
  const firstName = user?.name?.split(' ')[0] || 'Priya';
  const [stats, setStats] = useState({
    total_assigned: 0,
    resolved: 0,
    active: 0,
    reputation: 4.5,
    workload: 0,
    max_workload: 5
  });
  const [queries, setQueries] = useState([]);
  const [sentimentMetrics, setSentimentMetrics] = useState({
    stress_level: 0,
    satisfaction: 0,
    engagement: 0,
    burnout_risk: 0
  });
  const [routingLog, setRoutingLog] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isOnline, setIsOnline] = useState(true);
  const [expertStatuses, setExpertStatuses] = useState({});

  useEffect(() => {
    const fetchData = async () => {
      try {
        const userId = user?.id || 'EMP-007';
        
        // Fetch bench stats
        const statsRes = await fetch(`http://localhost:8000/stats/bench/${userId}`);
        const statsData = await statsRes.json();
        setStats(statsData);

        // Fetch assigned queries
        const queriesRes = await fetch(`http://localhost:8000/queries/${userId}?role=bench`);
        const queriesData = await queriesRes.json();
        setQueries(Array.isArray(queriesData) ? queriesData.slice(0, 3) : []);

        // Fetch sentiment metrics
        const sentimentRes = await fetch('http://localhost:8000/sentiment/metrics');
        const sentimentData = await sentimentRes.json();
        setSentimentMetrics(sentimentData);

        // Fetch routing log
        const routingRes = await fetch('http://localhost:8000/routing/log');
        const routingData = await routingRes.json();
        setRoutingLog(Array.isArray(routingData) ? routingData.slice(0, 3) : []);

        // Fetch all expert statuses
        const statusRes = await fetch('http://localhost:8000/experts/status');
        const statusData = await statusRes.json();
        const statusMap = {};
        statusData.forEach(expert => {
          statusMap[expert.id] = expert.is_online;
        });
        setExpertStatuses(statusMap);

        // Set my online status
        const myStatus = statusData.find(s => s.id === userId);
        if (myStatus) {
          setIsOnline(myStatus.is_online);
        }
      } catch (e) {
        console.error('Failed to fetch bench dashboard data:', e);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    // Refresh every 10 seconds
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, [user]);

  const updateOnlineStatus = async (isOnline) => {
    try {
      const userId = user?.id || 'EMP-007';
      await fetch(`http://localhost:8000/users/${userId}/status`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ is_online: isOnline })
      });
      setIsOnline(isOnline);
    } catch (e) {
      console.error('Failed to update status:', e);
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

  const resolutionRate = stats.total_assigned > 0 
    ? Math.round((stats.resolved / stats.total_assigned) * 100) 
    : 0;

  const capacityPercent = Math.round((stats.workload / stats.max_workload) * 100);

  const sentimentMetricsList = [
    { label: 'Overall Satisfaction', value: sentimentMetrics.satisfaction, color: sentimentMetrics.satisfaction > 70 ? 'var(--accent3)' : 'var(--accent4)', detail: `${sentimentMetrics.satisfaction > 70 ? 'High' : 'Moderate'} · ${sentimentMetrics.satisfaction}%` },
    { label: 'Engagement Score', value: sentimentMetrics.engagement, color: 'var(--accent)', detail: `${sentimentMetrics.engagement > 80 ? 'Very High' : 'Good'} · ${sentimentMetrics.engagement}%` },
    { label: 'Burnout Risk', value: sentimentMetrics.burnout_risk, color: sentimentMetrics.burnout_risk > 30 ? 'var(--accent5)' : 'var(--accent3)', detail: `${sentimentMetrics.burnout_risk > 30 ? 'Elevated' : 'Low'} · ${sentimentMetrics.burnout_risk}%` }
  ];

  return (
    <div>
      <div className="page-header">
        <div className="page-title">
          Dashboard
          {/* Online/Offline Toggle */}
          <span style={{marginLeft:'15px', fontSize:'14px', fontWeight:'normal'}}>
            <button
              onClick={() => updateOnlineStatus(!isOnline)}
              style={{
                padding:'6px 12px', borderRadius:'20px', border:'none', cursor:'pointer',
                background: isOnline ? '#22c55e' : '#6b7280', color:'#fff', fontSize:'12px',
                display:'inline-flex', alignItems:'center', gap:'6px', transition:'all 0.3s'
              }}
            >
              <span style={{
                display:'inline-block', width:'8px', height:'8px', borderRadius:'50%',
                background:'#fff', animation: isOnline ? 'pulse 2s infinite' : 'none'
              }}></span>
              {isOnline ? '🟢 Online' : '⚫ Offline'}
            </button>
          </span>
        </div>
        <div className="page-sub">
          Welcome back, <strong>{firstName}</strong> · Your expert overview
        </div>
      </div>

      {/* Expert Status Panel */}
      <div className="card" style={{marginBottom:'1rem'}}>
        <div className="card-title">Bench Experts Status</div>
        <div style={{display:'flex', flexWrap:'wrap', gap:'10px'}}>
          {Object.entries(expertStatuses).length === 0 && (
            <div className="small muted">No status data available</div>
          )}
          {Object.entries(expertStatuses).map(([id, online]) => (
            <div key={id} style={{
              display:'inline-flex', alignItems:'center', gap:'6px',
              padding:'6px 12px', borderRadius:'20px', background:'var(--bg2)',
              fontSize:'12px'
            }}>
              <span style={{
                display:'inline-block', width:'8px', height:'8px', borderRadius:'50%',
                background: online ? '#22c55e' : '#6b7280'
              }}></span>
              {id === (user?.id || 'EMP-007') ? 'You' : id.replace('EMP-', 'Expert ')}
              <span style={{color: online ? '#22c55e' : '#6b7280', fontWeight:'bold'}}>
                {online ? 'Online' : 'Offline'}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Stats */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-label">QUERIES ASSIGNED</div>
          <div className="stat-value" style={{ color: 'var(--accent)' }}>{stats.total_assigned}</div>
          <div className="stat-change stat-up">{stats.active} active</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">RESOLVED</div>
          <div className="stat-value" style={{ color: 'var(--accent3)' }}>{stats.resolved}</div>
          <div className="stat-change stat-up">{resolutionRate}% rate</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">REPUTATION SCORE</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{stats.reputation.toFixed(1)}★</div>
          <div className="stat-change muted">Your rating</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">WORKLOAD</div>
          <div className="stat-value" style={{ color: 'var(--accent2)' }}>{stats.workload}/{stats.max_workload}</div>
          <div className="stat-change stat-up">{capacityPercent}% capacity</div>
        </div>
      </div>

      {/* Two-col: Recent Queries + AI Routing */}
      <div className="two-col">
        {/* Recent Queries */}
        <div className="card">
          <div className="card-title">Recent Assigned Queries</div>
          {loading && <div className="small muted">Loading...</div>}
          {!loading && queries.length === 0 && (
            <div className="small muted" style={{padding:'2rem', textAlign:'center'}}>
              No queries assigned yet. Check back soon!
            </div>
          )}
          {!loading && queries.map(q => (
            <div
              key={q.id}
              className="query-item"
              onClick={() => onNavigate('assigned')}
              style={{cursor:'pointer'}}
            >
              <div className="query-header">
                <div className={`query-type-dot dot-${q.type || 'tech'}`} />
                <div className="query-title">{q.title}</div>
                <span className={`status-badge ${statusClass(q.status)}`}>{q.status || 'ASSIGNED'}</span>
              </div>
              <div className="query-body">{q.description}</div>
              <div className="query-footer">
                <span className="query-time mono">{formatDate(q.created_at)}</span>
                <span className="enc-lock">{q.anonymous ? '🔐 anonymous' : '🔐 encrypted'}</span>
              </div>
            </div>
          ))}
          <button className="btn-submit" style={{ width: '100%', marginTop: '0.5rem' }}
            onClick={() => onNavigate('assigned')}>
            View All Assigned →
          </button>
        </div>

        {/* AI Routing Status */}
        <div className="card">
          <div className="card-title">AI Routing Activity</div>
          {routingLog.length > 0 && (
            <div style={{ marginBottom: '1rem' }}>
              <div style={{
                fontFamily: 'var(--mono)', fontSize: '10px', color: 'var(--text3)',
                display: 'flex', flexDirection: 'column', gap: '6px',
              }}>
                {routingLog.slice(0, 5).map((r, i) => (
                  <div key={i} style={{padding:'6px', background:'rgba(99,131,255,0.05)', borderRadius:'4px'}}>
                    <span style={{ color: r.type === 'tech' ? 'var(--accent3)' : r.type === 'mental' ? 'var(--accent5)' : 'var(--accent4)' }}>
                      [{formatDate(r.time)}]
                    </span>
                    <br/>
                    {r.title?.substring(0, 35)}... → {r.expert_name?.split(' ')[0] || 'You'}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Workload bars */}
          <div className="card-title" style={{ fontSize: '11px', marginBottom: '0.5rem' }}>My Workload Today</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div>
              <div className="flex-between mb-12">
                <span className="small muted">Capacity Used</span>
                <span className="small mono">{stats.workload}/{stats.max_workload}</span>
              </div>
              <div className="prog-bar-wrap">
                <div className="prog-bar" style={{ width: `${capacityPercent}%`, background: capacityPercent > 80 ? 'var(--accent5)' : capacityPercent > 50 ? 'var(--accent4)' : 'var(--accent3)' }} />
              </div>
            </div>
            <div>
              <div className="flex-between mb-12">
                <span className="small muted">Resolution Rate</span>
                <span className="small mono">{resolutionRate}%</span>
              </div>
              <div className="prog-bar-wrap">
                <div className="prog-bar" style={{ width: `${resolutionRate}%`, background: resolutionRate > 80 ? 'var(--accent3)' : 'var(--accent4)' }} />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Sentiment Overview */}
      <div className="card" style={{ marginBottom: '1rem' }}>
        <div className="card-title">Platform Sentiment Overview</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {sentimentMetricsList.map((m, i) => (
            <div key={i}>
              <div className="flex-between mb-12">
                <span className="small muted">{m.label}</span>
                <span className="small mono" style={{ color: m.color }}>{m.detail}</span>
              </div>
              <div className="sentiment-track">
                <div className="sentiment-fill" style={{ width: `${m.value}%`, background: m.color }} />
              </div>
            </div>
          ))}
        </div>
        <div className="divider" />
        <div className="alert-banner alert-success" style={{ marginBottom: 0 }}>
          🌟 {resolutionRate > 70 ? 'Performance excellent' : 'Keep up the good work'} — Resolution rate: {resolutionRate}%
        </div>
      </div>
    </div>
  );
};

export default BenchDashboard;
