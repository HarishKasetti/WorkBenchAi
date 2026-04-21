import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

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
    max_workload: 5,
    bench_days: 0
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
  const [assignedProject, setAssignedProject] = useState('');
  const [isProjectInputOpen, setIsProjectInputOpen] = useState(false);
  const [newProjectName, setNewProjectName] = useState('');
  const [trainingRecs, setTrainingRecs] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const userId = user?.id || 'EMP-007';
        const token  = user?.token;

        // Fetch bench stats
        const statsRes = await authFetch(`/stats/bench/${userId}`, {}, token);
        if (statsRes.ok) {
          const statsData = await statsRes.json();
          setStats(statsData);

          // Fetch training recs only for idle experts (workload=0, no project checked after user fetch)
          const recRes = await authFetch(`/bench/training-recommendations/${userId}`, {}, token);
          if (recRes.ok) {
            const recData = await recRes.json();
            setTrainingRecs(recData.recommendations || []);
          }
        }

        // Fetch user data for project assignment
        const userRes = await authFetch(`/users/${userId}`, {}, token);
        if (userRes.ok) {
          const userData = await userRes.json();
          setAssignedProject(userData.assigned_project || '');
        }

        // Fix #14 — server-side limit=3 for recent queries
        const queriesRes = await authFetch(`/queries/${userId}?role=bench&limit=3`, {}, token);
        if (queriesRes.ok) {
          const queriesData = await queriesRes.json();
          setQueries(Array.isArray(queriesData) ? queriesData : []);
        }

        // Fix — /sentiment/metrics and /routing/log require hr/admin role and will
        // return 403 for bench users — only fetch /experts/status which is accessible.
        const statusRes = await authFetch('/experts/status', {}, token);
        if (statusRes.ok) {
          const statusData = await statusRes.json();
          const statusMap = {};
          statusData.forEach(expert => { statusMap[expert.id] = expert.is_online; });
          setExpertStatuses(statusMap);
          const myStatus = statusData.find(s => s.id === userId);
          if (myStatus) setIsOnline(myStatus.is_online);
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

  const updateOnlineStatus = async (status) => {
    try {
      const userId = user?.id || 'EMP-007';
      await authFetch(`/users/${userId}/status`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ is_online: status }),
      }, user?.token);
      setIsOnline(status);
    } catch (e) {
      console.error('Failed to update status:', e);
    }
  };

  const updateProject = async (projectName) => {
    try {
      const userId = user?.id || 'EMP-007';
      await authFetch(`/users/${userId}/project`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ assigned_project: projectName }),
      }, user?.token);
      setAssignedProject(projectName);
      setIsProjectInputOpen(false);
      setNewProjectName('');
    } catch (e) {
      console.error('Failed to update assigned project:', e);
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

      {assignedProject && (
        <div className="alert-banner" style={{ background: 'var(--accent)', color: 'white', borderRadius: '8px', padding: '16px', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <div style={{ fontWeight: 'bold', fontSize: '16px' }}>Assigned to Project: {assignedProject}</div>
            <div style={{ fontSize: '12px', opacity: 0.9 }}>You are currently on a project. You cannot take new queries.</div>
          </div>
          <button 
            onClick={() => updateProject('')}
            style={{ padding: '6px 12px', borderRadius: '6px', border: 'none', background: 'rgba(255,255,255,0.2)', color: 'white', cursor: 'pointer', fontWeight: 'bold' }}>
            Leave Project
          </button>
        </div>
      )}

      {/* Expert Status Panel */}
      <div className="card" style={{marginBottom:'1rem'}}>
        <div className="card-title" style={{ display: 'flex', justifyContent: 'space-between' }}>
          <span>Bench Experts Status</span>
          {!assignedProject && !isProjectInputOpen && (
            <button className="small-btn primary" onClick={() => setIsProjectInputOpen(true)}>Assign to Project</button>
          )}
        </div>
        {isProjectInputOpen && (
          <div style={{ marginBottom: '1rem', display: 'flex', gap: '8px' }}>
            <input 
              className="form-input" 
              placeholder="Enter Project Name..." 
              value={newProjectName} 
              onChange={(e) => setNewProjectName(e.target.value)} 
              style={{ maxWidth: '300px' }} 
            />
            <button className="small-btn primary" onClick={() => updateProject(newProjectName)} disabled={!newProjectName.trim()}>Save</button>
            <button className="small-btn" onClick={() => setIsProjectInputOpen(false)}>Cancel</button>
          </div>
        )}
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
        <div className="stat-card">
          <div className="stat-label">BENCH DURATION</div>
          <div className="stat-value" style={{ color: stats.bench_days > 14 ? 'var(--accent5)' : 'var(--accent3)' }}>
            {assignedProject ? '—' : `${stats.bench_days}d`}
          </div>
          <div className="stat-change muted">
            {assignedProject ? 'On project' : stats.bench_days > 14 ? '⚠️ Long bench' : 'On bench'}
          </div>
        </div>
      </div>

      {/* Two-col: Recent Queries + AI Routing */}
      <div className="two-col">
        {/* Recent Queries */}
        <div className="card">
          <div className="card-title">Recent Assigned Queries</div>
          {loading && <div className="small muted">Loading...</div>}
          {assignedProject ? (
            <div className="small muted" style={{padding:'2rem', textAlign:'center'}}>
              <div style={{fontSize:'2rem', marginBottom:'1rem'}}>🔒</div>
              Queries are disabled while you are assigned to a project.
            </div>
          ) : (
            <>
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
            </>
          )}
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

      {/* Training Recommendations — shown only for idle experts */}
      {!assignedProject && stats.workload === 0 && trainingRecs.length > 0 && (
        <div className="card" style={{ marginBottom: '1rem', border: '1px solid var(--accent4)', background: 'linear-gradient(135deg, rgba(245,158,11,0.05), rgba(99,131,255,0.05))' }}>
          <div className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span>🎓</span> Recommended Training — Turn Idle Time Into Value
          </div>
          <div style={{ fontSize: '12px', color: 'var(--text3)', marginBottom: '1rem' }}>
            These skills are in high demand across open and escalated queries but not in your current skillset.
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {trainingRecs.map((rec, i) => (
              <div key={i} style={{ padding: '12px', background: 'var(--bg2)', borderRadius: '10px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ fontWeight: '600', marginBottom: '4px' }}>{rec.course.title}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text3)' }}>
                    {rec.course.provider} · {rec.course.duration} · Skill: <strong>{rec.skill}</strong>
                  </div>
                  <div style={{ fontSize: '10px', color: 'var(--accent5)', marginTop: '3px' }}>
                    {rec.demand_count} open {rec.demand_count === 1 ? 'query' : 'queries'} need this skill
                  </div>
                </div>
                <span style={{ padding: '4px 10px', background: 'var(--accent4)', color: '#000', borderRadius: '12px', fontSize: '11px', fontWeight: 'bold', whiteSpace: 'nowrap', marginLeft: '12px' }}>
                  Enroll →
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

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
