import React, { useState, useEffect } from 'react';

const Analytics = () => {
  const [stats, setStats] = useState({
    total_queries: 0,
    resolved: 0,
    escalated: 0,
    resolution_rate: 0
  });
  const [routingLog, setRoutingLog] = useState([]);
  const [benchExperts, setBenchExperts] = useState([]);
  const [skillGaps, setSkillGaps] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Fetch dashboard stats
        const statsRes = await fetch('http://localhost:8000/stats/dashboard');
        const statsData = await statsRes.json();
        setStats(statsData);

        // Fetch routing log
        const routingRes = await fetch('http://localhost:8000/routing/log');
        const routingData = await routingRes.json();
        setRoutingLog(Array.isArray(routingData) ? routingData : []);

        // Fetch bench experts
        const expertsRes = await fetch('http://localhost:8000/users?role=bench');
        const expertsData = await expertsRes.json();
        setBenchExperts(Array.isArray(expertsData) ? expertsData : []);

        // Fetch skill gaps
        const gapsRes = await fetch('http://localhost:8000/skill-gaps');
        const gapsData = await gapsRes.json();
        setSkillGaps(Array.isArray(gapsData) ? gapsData : []);
      } catch (e) {
        console.error('Failed to fetch analytics data:', e);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, []);

  const utilizedCount = benchExperts.filter(e => e.workload > 0).length;
  const totalExperts = benchExperts.length || 6;
  const utilizationRate = totalExperts > 0 ? Math.round((utilizedCount / totalExperts) * 100) : 0;

  // Calculate cost saved (mock calculation: ₹50,000 per query resolved internally)
  const costSaved = stats.resolved * 50000;

  const formatCurrency = (amount) => {
    if (amount >= 100000) return `₹${(amount / 100000).toFixed(1)}L`;
    return `₹${amount.toLocaleString()}`;
  };

  return (
    <div className="page active" id="page-analytics">
      <div className="page-header">
        <div className="page-title">HR Analytics Dashboard</div>
        <div className="page-sub">Real-time insights on workforce utilization and query resolution</div>
      </div>

      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-label">COST SAVED</div>
          <div className="stat-value" style={{color:'var(--accent3)'}}>{formatCurrency(costSaved)}</div>
          <div className="stat-change stat-up">↑ vs external consultants</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">BENCH UTILIZED</div>
          <div className="stat-value" style={{color:'var(--accent)'}}>{utilizedCount}/{totalExperts}</div>
          <div className="stat-change stat-up">↑ {utilizationRate}% utilization</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">QUERIES THIS MONTH</div>
          <div className="stat-value" style={{color:'var(--accent2)'}}>{stats.total_queries}</div>
          <div className="stat-change stat-up">↑ Total processed</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">RESOLUTION RATE</div>
          <div className="stat-value" style={{color:'var(--accent4)'}}>{stats.resolution_rate}%</div>
          <div className="stat-change stat-up">↑ Successfully resolved</div>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card" style={{ marginTop: '1rem' }}>
        <div className="card-title">Recent Routing Activity</div>
        {loading && <div className="small muted">Loading...</div>}
        {!loading && routingLog.length === 0 && (
          <div className="small muted">No recent routing activity.</div>
        )}
        {!loading && routingLog.slice(0, 5).map((r, i) => (
          <div key={i} style={{padding:'0.75rem', borderBottom:'1px solid var(--border)', display:'flex', justifyContent:'space-between', alignItems:'center'}}>
            <div>
              <div style={{fontWeight:600}}>{r.title}</div>
              <div className="small muted">Assigned to: {r.expert_name}</div>
            </div>
            <span className={`status-badge ${r.type === 'tech' ? 'status-assigned' : r.type === 'mental' ? 'status-resolved' : 'status-pending'}`}>
              {r.type}
            </span>
          </div>
        ))}
      </div>

      {/* Two column layout */}
      <div className="two-col" style={{marginTop:'1rem'}}>
        {/* Skill Gaps */}
        <div className="card">
          <div className="card-title">Top Skill Gaps</div>
          {skillGaps.slice(0, 5).map((gap, i) => (
            <div key={i} style={{marginBottom:'1rem'}}>
              <div className="flex-between mb-12">
                <span className="small">{gap.skill}</span>
                <span className="small mono" style={{color:'var(--accent5)'}}>{gap.demand} queries</span>
              </div>
              <div className="prog-bar-wrap">
                <div className="prog-bar" style={{width:`${Math.min(gap.demand * 5, 100)}%`, background:'var(--accent5)'}} />
              </div>
            </div>
          ))}
        </div>

        {/* Escalated Queries */}
        <div className="card">
          <div className="card-title">Escalated Queries</div>
          <div style={{textAlign:'center', padding:'2rem'}}>
            <div className="stat-value" style={{color:'var(--accent5)'}}>{stats.escalated}</div>
            <div className="small muted">Queries escalated to Tier 3</div>
            <div className="small" style={{marginTop:'1rem', color:'var(--accent4)'}}>
              {stats.escalated > 0 ? 'Review skill gaps to reduce escalations' : 'Great! No escalations'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
