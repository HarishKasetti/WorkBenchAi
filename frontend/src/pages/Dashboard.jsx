import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const statusClass = (s) => {
  if (!s) return 'status-assigned';
  const v = s.toLowerCase();
  if (v.includes('resolv')) return 'status-resolved';
  if (v.includes('escalat')) return 'status-escalated';
  if (v.includes('pending') || v.includes('ai')) return 'status-pending';
  return 'status-assigned';
};

const Dashboard = ({ user }) => {
  const [queries, setQueries] = useState([]);
  const [stats, setStats] = useState({
    total_queries: 0,
    resolved: 0,
    pending: 0,
    resolution_rate: 0,
    avg_response_time: '0h'
  });
  const [routingLog, setRoutingLog] = useState([]);
  const [sentimentMetrics, setSentimentMetrics] = useState({
    stress_level: 0,
    satisfaction: 0,
    engagement: 0,
    burnout_risk: 0
  });
  const [routingSteps, setRoutingSteps] = useState([
    'Query classification complete',
    'Skill graph traversed',
    'Bench matches found',
    'Reputation score applied',
    'Session scheduled'
  ]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const id    = user?.id || 'EMP-001';
        const token = user?.token;

        // Fix #14 — server-side limit=3 so we never transfer the whole query list
        const queriesRes  = await authFetch(`/queries/${id}?role=employee&limit=3`, {}, token);
        const queriesData = await queriesRes.json();
        setQueries(Array.isArray(queriesData) ? queriesData : []);

        // Fetch dashboard stats (accessible by all roles)
        const statsRes = await authFetch('/stats/dashboard', {}, token);
        if (statsRes.ok) {
          const statsData = await statsRes.json();
          setStats(statsData);
        }

        // Fix — routing log and sentiment metrics require hr/admin; skip for employees
        if (user?.role === 'hr' || user?.role === 'admin') {
          const routingRes = await authFetch('/routing/log', {}, token);
          if (routingRes.ok) {
            const routingData = await routingRes.json();
            setRoutingLog(Array.isArray(routingData) ? routingData.slice(0, 5) : []);
          }
          const sentimentRes = await authFetch('/sentiment/metrics', {}, token);
          if (sentimentRes.ok) {
            const sentimentData = await sentimentRes.json();
            setSentimentMetrics(sentimentData);
          }
        }

        // Update routing steps based on actual data
        if (Array.isArray(queriesData) && queriesData.length > 0 && queriesData[0]?.ai_analysis) {
          const analysis = queriesData[0].ai_analysis;
          setRoutingSteps([
            `Query classified as ${analysis.type}`,
            `Skills identified: ${analysis.suggested_skills?.join(', ') || 'N/A'}`,
            `Sentiment detected: ${analysis.sentiment}`,
            'Expert matched by AI',
            'Session ready'
          ]);
        }
      } catch (e) {
        console.error('Failed to fetch dashboard data:', e);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    // Refresh every 10 seconds
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, [user]);

  const displayQueries = queries.slice(0, 3);

  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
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

  return (
    <div>
      {/* Page header */}
      <div className="page-header">
        <div className="page-title">Dashboard</div>
        <div className="page-sub">
          Welcome back, <strong>{user?.name?.split(' ')[0] || 'Alex'}</strong> · Here's your overview
        </div>
      </div>

      {/* Stats row */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-label">QUERIES RAISED</div>
          <div className="stat-value" style={{ color: 'var(--accent)' }}>{stats.total_queries}</div>
          <div className="stat-change stat-up">Your queries</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">RESOLVED</div>
          <div className="stat-value" style={{ color: 'var(--accent3)' }}>
            {stats.resolved}
          </div>
          <div className="stat-change stat-up">{stats.resolution_rate}% rate</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">PENDING</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>
            {stats.pending}
          </div>
          <div className="stat-change muted">Being matched</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">AVG RESPONSE</div>
          <div className="stat-value" style={{ color: 'var(--accent2)' }}>{stats.avg_response_time}</div>
          <div className="stat-change stat-up">Team average</div>
        </div>
      </div>

      {/* Two-col: Recent Queries + AI Routing */}
      <div className="two-col">
        {/* Recent Queries */}
        <div className="card">
          <div className="card-title">Recent Queries</div>
          {loading && <div className="small muted">Loading queries...</div>}
          {!loading && displayQueries.length === 0 && (
            <div className="small muted" style={{padding:'2rem', textAlign:'center'}}>
              No queries yet. <a href="#" onClick={() => window.location.hash='raise-query'}>Create your first query</a>
            </div>
          )}
          {!loading && displayQueries.map(q => (
            <div key={q.id} className="query-item">
              <div className="query-header">
                <div className={`query-type-dot dot-${q.type || 'tech'}`} />
                <div className="query-title">{q.title}</div>
                <span className={`status-badge ${statusClass(q.status)}`}>{q.status}</span>
              </div>
              <div className="query-body">{q.description}</div>
              <div className="query-footer">
                <span className="query-time mono">
                  {formatDate(q.created_at)}
                </span>
                <span className="enc-lock">{q.anonymous ? '🔐 anonymous' : '🔐 encrypted'}</span>
              </div>
            </div>
          ))}
        </div>

        {/* AI Routing Status */}
        <div className="card">
          <div className="card-title">AI Routing Status</div>
          <div className="ai-routing-panel">
            {routingSteps.map((step, i) => (
              <div key={i} className="routing-step done">
                <div className="routing-dot" />
                {step}
              </div>
            ))}
          </div>
          {queries.length > 0 && queries[0]?.assigned_to && (
            <div className="alert-banner alert-success" style={{ marginTop: '0.75rem', marginBottom: 0 }}>
              ✅ Query assigned to expert
            </div>
          )}

          {/* Routing log */}
          {routingLog.length > 0 && (
            <div style={{ marginTop: '0.75rem' }}>
              <div className="card-title" style={{ fontSize: '11px', marginBottom: '0.5rem' }}>
                Recent Routing Activity
              </div>
              <div style={{
                fontFamily: 'var(--mono)', fontSize: '10px', color: 'var(--text3)',
                display: 'flex', flexDirection: 'column', gap: '4px',
                maxHeight: '90px', overflow: 'hidden',
              }}>
                {routingLog.slice(0, 5).map((r, i) => (
                  <div key={i}>
                    <span style={{ color: r.type === 'tech' ? 'var(--accent3)' : r.type === 'mental' ? 'var(--accent5)' : 'var(--accent4)' }}>
                      [{formatTime(r.time)}]
                    </span> {r.title?.substring(0, 30)}... → {r.expert_name?.split(' ')[0]}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Sentiment Overview */}
      <div className="card" style={{ marginBottom: '1rem' }}>
        <div className="card-title">Sentiment Overview · Based on Your Queries</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Stress Level</span>
              <span className="small mono" style={{ color: sentimentMetrics.stress_level > 50 ? 'var(--accent5)' : 'var(--accent3)' }}>
                {sentimentMetrics.stress_level > 50 ? 'High' : sentimentMetrics.stress_level > 30 ? 'Moderate' : 'Low'} · {sentimentMetrics.stress_level}%
              </span>
            </div>
            <div className="sentiment-track">
              <div className="sentiment-fill" style={{ width: `${sentimentMetrics.stress_level}%`, background: sentimentMetrics.stress_level > 50 ? 'var(--accent5)' : 'var(--accent3)' }} />
            </div>
          </div>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Query Resolution Satisfaction</span>
              <span className="small mono" style={{ color: sentimentMetrics.satisfaction > 70 ? 'var(--accent3)' : 'var(--accent4)' }}>
                {sentimentMetrics.satisfaction > 70 ? 'High' : 'Moderate'} · {sentimentMetrics.satisfaction}%
              </span>
            </div>
            <div className="sentiment-track">
              <div className="sentiment-fill" style={{ width: `${sentimentMetrics.satisfaction}%`, background: sentimentMetrics.satisfaction > 70 ? 'var(--accent3)' : 'var(--accent4)' }} />
            </div>
          </div>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Engagement Score</span>
              <span className="small mono" style={{ color: 'var(--accent)' }}>
                {sentimentMetrics.engagement > 80 ? 'Very High' : 'Good'} · {sentimentMetrics.engagement}%
              </span>
            </div>
            <div className="sentiment-track">
              <div className="sentiment-fill" style={{ width: `${sentimentMetrics.engagement}%`, background: 'var(--accent)' }} />
            </div>
          </div>
          <div>
            <div className="flex-between mb-12">
              <span className="small muted">Burnout Risk</span>
              <span className="small mono" style={{ color: sentimentMetrics.burnout_risk > 50 ? 'var(--accent5)' : 'var(--accent3)' }}>
                {sentimentMetrics.burnout_risk > 50 ? 'High' : sentimentMetrics.burnout_risk > 25 ? 'Moderate' : 'Low'} · {sentimentMetrics.burnout_risk}%
              </span>
            </div>
            <div className="sentiment-track">
              <div className="sentiment-fill" style={{ width: `${sentimentMetrics.burnout_risk}%`, background: sentimentMetrics.burnout_risk > 50 ? 'var(--accent5)' : sentimentMetrics.burnout_risk > 25 ? 'var(--accent4)' : 'var(--accent3)' }} />
            </div>
          </div>
        </div>
        <div className="divider" />
        <div className="alert-banner alert-info" style={{ marginBottom: 0 }}>
          🤖 AI Sentiment: Based on {queries.length} queries. {sentimentMetrics.burnout_risk > 30 ? 'Consider wellness support.' : 'Positive trend detected.'}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
