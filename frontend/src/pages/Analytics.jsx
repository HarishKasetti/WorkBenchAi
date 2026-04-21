import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const Analytics = ({ user }) => {
  const [stats, setStats] = useState({ total_queries: 0, resolved: 0, escalated: 0, resolution_rate: 0 });
  const [routingLog, setRoutingLog]           = useState([]);
  const [benchExperts, setBenchExperts]       = useState([]);
  const [skillGaps, setSkillGaps]             = useState([]);
  const [costReport, setCostReport]           = useState(null);
  const [utilization, setUtilization]         = useState([]);
  const [slaBreaches, setSlaBreaches]         = useState([]);
  const [loading, setLoading]                 = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, routingRes, expertsRes, gapsRes, costRes, utilRes, slaRes] = await Promise.all([
          authFetch('/stats/dashboard', {}, user?.token),
          authFetch('/routing/log', {}, user?.token),
          authFetch('/experts/status', {}, user?.token),
          authFetch('/skill-gaps', {}, user?.token),
          authFetch('/bench/cost-report', {}, user?.token),
          authFetch('/bench/utilization', {}, user?.token),
          authFetch('/bench/sla-breaches', {}, user?.token),
        ]);
        if (statsRes.ok)   setStats(await statsRes.json());
        if (routingRes.ok) setRoutingLog(Array.isArray(await routingRes.json()) ? await (await authFetch('/routing/log', {}, user?.token)).json() : []);
        if (expertsRes.ok) setBenchExperts(Array.isArray(await expertsRes.json()) ? await (await authFetch('/experts/status', {}, user?.token)).json() : []);
        if (gapsRes.ok)    setSkillGaps(Array.isArray(await gapsRes.json()) ? await (await authFetch('/skill-gaps', {}, user?.token)).json() : []);
        if (costRes.ok)    setCostReport(await costRes.json());
        if (utilRes.ok)    setUtilization(await utilRes.json());
        if (slaRes.ok)     setSlaBreaches(await slaRes.json());
      } catch (e) {
        console.error('Failed to fetch analytics data:', e);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const utilizedCount = benchExperts.filter(e => e.workload > 0).length;
  const totalExperts = benchExperts.length || 5;
  const utilizationRate = totalExperts > 0 ? Math.round((utilizedCount / totalExperts) * 100) : 0;
  const costSaved = stats.resolved * 50000;
  const formatCurrency = (n) => n >= 100000 ? `₹${(n / 100000).toFixed(1)}L` : `₹${(n || 0).toLocaleString()}`;
  const utilColor = (pct) => pct >= 75 ? 'var(--accent3)' : pct >= 40 ? 'var(--accent4)' : 'var(--accent5)';

  return (
    <div className="page active" id="page-analytics">
      <div className="page-header">
        <div className="page-title">HR Analytics Dashboard</div>
        <div className="page-sub">Real-time insights on bench cost, utilization &amp; query resolution</div>
      </div>

      {/* SLA Breach Alert Banner */}
      {slaBreaches.length > 0 && (
        <div style={{ background: 'rgba(239,68,68,0.12)', border: '1px solid var(--accent5)', borderRadius: '10px', padding: '12px 16px', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <div style={{ fontWeight: 700, color: 'var(--accent5)', fontSize: '14px' }}>🚨 {slaBreaches.length} SLA {slaBreaches.length === 1 ? 'Breach' : 'Breaches'} Detected</div>
            <div className="small muted">{slaBreaches.map(b => b.title).slice(0, 2).join(' · ')}</div>
          </div>
          <span style={{ padding: '4px 10px', background: 'var(--accent5)', color: '#fff', borderRadius: '20px', fontSize: '11px', fontWeight: 700 }}>ACTION REQUIRED</span>
        </div>
      )}

      {/* KPI Stats */}
      <div className="stats-row">
        <div className="stat-card">
          <div className="stat-label">BENCH BURN / DAY</div>
          <div className="stat-value" style={{ color: 'var(--accent5)' }}>{formatCurrency(costReport?.total_daily_burn || 0)}</div>
          <div className="stat-change stat-down">↓ Idle salary cost</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">MONTHLY PROJECTED</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{formatCurrency(costReport?.total_monthly_projected || 0)}</div>
          <div className="stat-change stat-down">↓ If bench unchanged</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">COST SAVED</div>
          <div className="stat-value" style={{ color: 'var(--accent3)' }}>{formatCurrency(costSaved)}</div>
          <div className="stat-change stat-up">↑ vs external consultants</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">RESOLUTION RATE</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{stats.resolution_rate}%</div>
          <div className="stat-change stat-up">↑ Successfully resolved</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">SLA BREACHES</div>
          <div className="stat-value" style={{ color: slaBreaches.length > 0 ? 'var(--accent5)' : 'var(--accent3)' }}>{slaBreaches.length}</div>
          <div className="stat-change" style={{ color: slaBreaches.length > 0 ? 'var(--accent5)' : 'var(--text3)' }}>Open violations</div>
        </div>
      </div>

      {/* Utilization Rate Table */}
      <div className="card" style={{ marginTop: '1rem' }}>
        <div className="card-title">📊 Expert Utilization Rate <span style={{ fontSize: '11px', fontWeight: 400, color: 'var(--text3)', marginLeft: '8px' }}>Target: ≥75% (Industry benchmark)</span></div>
        {utilization.length === 0 && <div className="small muted">Loading utilization…</div>}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {utilization.map(e => (
            <div key={e.id} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div style={{ width: '130px', fontWeight: 600, fontSize: '13px', flexShrink: 0 }}>{e.name.split(' ')[0]}</div>
              <div style={{ flex: 1, background: 'var(--bg2)', borderRadius: '20px', height: '8px', overflow: 'hidden' }}>
                <div style={{ width: `${e.utilization_pct}%`, height: '100%', background: utilColor(e.utilization_pct), transition: 'width 0.6s ease', borderRadius: '20px' }} />
              </div>
              <div style={{ width: '45px', textAlign: 'right', fontWeight: 700, color: utilColor(e.utilization_pct), fontSize: '13px' }}>{e.utilization_pct}%</div>
              <div style={{ width: '90px', fontSize: '10px', color: e.on_project ? 'var(--accent3)' : 'var(--text3)' }}>
                {e.on_project ? '📋 On Project' : `${e.total_queries} queries`}
              </div>
            </div>
          ))}
        </div>
        <div style={{ marginTop: '1rem', padding: '8px 12px', background: 'var(--bg2)', borderRadius: '8px', fontSize: '11px', color: 'var(--text3)', display: 'flex', gap: '20px' }}>
          <span>🟢 ≥75% Good</span><span>🟡 40–74% At Risk</span><span>🔴 &lt;40% Critical</span>
        </div>
      </div>

      {/* Bench Cost Breakdown */}
      {costReport?.experts && costReport.experts.filter(e => e.on_bench).length > 0 && (
        <div className="card" style={{ marginTop: '1rem' }}>
          <div className="card-title">💸 Bench Cost Breakdown</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0' }}>
            {costReport.experts.filter(e => e.on_bench).map(e => (
              <div key={e.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 0', borderBottom: '1px solid var(--border)' }}>
                <div>
                  <div style={{ fontWeight: 600, fontSize: '13px' }}>{e.name}</div>
                  <div className="small muted">{e.bench_days}d on bench · ₹{(e.daily_rate || 0).toLocaleString()}/day</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontWeight: 700, color: e.bench_days > 14 ? 'var(--accent5)' : 'var(--accent4)', fontSize: '14px' }}>
                    {formatCurrency(e.cost_so_far || 0)}
                  </div>
                  <div className="small muted">cost so far</div>
                </div>
              </div>
            ))}
          </div>
          <div style={{ marginTop: '1rem', padding: '12px', background: 'rgba(239,68,68,0.07)', borderRadius: '8px', display: 'flex', justifyContent: 'space-between' }}>
            <span style={{ fontWeight: 700, color: 'var(--accent5)' }}>Total Daily Bench Burn</span>
            <span style={{ fontWeight: 700, color: 'var(--accent5)', fontSize: '1.1rem' }}>{formatCurrency(costReport.total_daily_burn)}</span>
          </div>
        </div>
      )}

      {/* Two column layout */}
      <div className="two-col" style={{ marginTop: '1rem' }}>
        <div className="card">
          <div className="card-title">Top Skill Gaps</div>
          {skillGaps.slice(0, 5).map((gap, i) => (
            <div key={i} style={{ marginBottom: '1rem' }}>
              <div className="flex-between mb-12">
                <span className="small">{gap.skill}</span>
                <span className="small mono" style={{ color: 'var(--accent5)' }}>{gap.demand} queries</span>
              </div>
              <div className="prog-bar-wrap">
                <div className="prog-bar" style={{ width: `${Math.min((gap.demand || 0) * 5, 100)}%`, background: 'var(--accent5)' }} />
              </div>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-title">Recent Routing Activity</div>
          {loading && <div className="small muted">Loading...</div>}
          {!loading && routingLog.length === 0 && <div className="small muted">No recent routing activity.</div>}
          {routingLog.slice(0, 5).map((r, i) => (
            <div key={i} style={{ padding: '0.6rem 0', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ fontWeight: 600, fontSize: '13px' }}>{r.title}</div>
                <div className="small muted">→ {r.expert_name}</div>
              </div>
              <span className={`status-badge ${r.type === 'tech' ? 'status-assigned' : r.type === 'mental' ? 'status-resolved' : 'status-pending'}`}>{r.type}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Analytics;

