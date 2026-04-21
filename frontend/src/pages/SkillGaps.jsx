import React, { useState, useEffect } from 'react';
import { authFetch } from '../api';

const SEVERITY_ORDER = ['critical', 'moderate', 'low'];

const SkillGaps = ({ user }) => {
  const [toasts, setToasts] = useState([]);
  const [resolved, setResolved] = useState([]);
  const [skillGaps, setSkillGaps] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSkillGaps = async () => {
      try {
        const response = await authFetch('/skill-gaps', {}, user?.token);
        const data = await response.json();
        
        // Transform backend data to frontend format
        const transformed = Array.isArray(data) ? data.map((gap, index) => {
          const demand = gap.demand || 1;
          const severity = demand > 15 ? 'critical' : demand > 8 ? 'moderate' : 'low';
          const icons = { critical: '🚨', moderate: '⚠️', low: '📋' };
          const colors = { 
            critical: { color: 'var(--accent5)', border: 'rgba(248,113,113,0.2)', bg: 'rgba(248,113,113,0.04)', bar: 'var(--accent5)' },
            moderate: { color: 'var(--accent4)', border: 'rgba(245,158,11,0.2)', bg: 'rgba(245,158,11,0.04)', bar: 'var(--accent4)' },
            low: { color: 'var(--accent)', border: 'rgba(99,131,255,0.2)', bg: 'rgba(99,131,255,0.04)', bar: 'var(--accent)' }
          };
          
          return {
            id: `sg-${index}`,
            severity,
            icon: icons[severity],
            color: colors[severity].color,
            borderColor: colors[severity].border,
            bgColor: colors[severity].bg,
            title: `${severity.charAt(0).toUpperCase() + severity.slice(1)} Gap · ${gap.skill}`,
            subtitle: `${demand} queries affected · Demand exceeds available expertise`,
            barWidth: Math.min(demand * 5, 100),
            barColor: colors[severity].bar,
            barLabel: `${demand} queries require this skill`,
            skill: gap.skill,
            demand: gap.demand
          };
        }) : [];
        
        setSkillGaps(transformed);
      } catch (e) {
        console.error('Failed to fetch skill gaps:', e);
        setSkillGaps([]);
      } finally {
        setLoading(false);
      }
    };

    fetchSkillGaps();
  }, []);

  const showToast = (msg, id) => {
    const tid = Date.now();
    setToasts(prev => [...prev, { id: tid, msg }]);
    setResolved(prev => [...prev, id]);
    setTimeout(() => setToasts(prev => prev.filter(t => t.id !== tid)), 4000);
  };

  const sorted = [...skillGaps].sort(
    (a, b) => SEVERITY_ORDER.indexOf(a.severity) - SEVERITY_ORDER.indexOf(b.severity)
  );

  const critCount = skillGaps.filter(g => g.severity === 'critical').length;
  const modCount  = skillGaps.filter(g => g.severity === 'moderate').length;
  const lowCount  = skillGaps.filter(g => g.severity === 'low').length;

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Skill Gap Detection</div>
        <div className="page-sub">
          AI-identified recurring unresolved query patterns → hiring & reskilling recommendations
        </div>
      </div>

      {/* Summary banner */}
      <div className="alert-banner alert-warn">
        🔍 {loading ? 'Loading...' : `${skillGaps.length} skill gaps detected`} — {critCount} critical, {modCount} moderate, {lowCount} low priority.
      </div>

      {/* Stats */}
      <div className="stats-row" style={{ gridTemplateColumns: 'repeat(4,1fr)', marginBottom: '1.5rem' }}>
        <div className="stat-card">
          <div className="stat-label">TOTAL GAPS</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{skillGaps.length}</div>
          <div className="stat-change muted">Identified by AI</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">CRITICAL</div>
          <div className="stat-value" style={{ color: 'var(--accent5)' }}>{critCount}</div>
          <div className="stat-change stat-down">Hire immediately</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">QUERIES LOST</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>{skillGaps.reduce((sum, g) => sum + (g.demand || 0), 0)}</div>
          <div className="stat-change stat-down">Total affected</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">TOP SKILL NEEDED</div>
          <div className="stat-value" style={{ color: 'var(--accent3)', fontSize: '1rem' }}>{skillGaps[0]?.skill?.substring(0, 10) || 'N/A'}</div>
          <div className="stat-change stat-up">Highest demand</div>
        </div>
      </div>

      {/* Gap cards */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {loading && <div className="card" style={{textAlign:'center', padding:'2rem'}}><div className="small muted">Analyzing skill gaps...</div></div>}
        {!loading && sorted.length === 0 && (
          <div className="card" style={{textAlign:'center', padding:'2rem'}}>
            <div className="small muted">No skill gaps detected. Great job!</div>
          </div>
        )}
        {!loading && sorted.map(g => (
          <div
            key={g.id}
            className="card"
            style={{
              borderColor: g.borderColor,
              background: `var(--card)`,
              opacity: resolved.includes(g.id) ? 0.6 : 1,
              transition: 'opacity 0.4s',
            }}
          >
            <div className="flex-between mb-12">
              <div>
                <div style={{ fontSize: '13px', fontWeight: 600, color: g.color }}>
                  {g.icon} {g.title}
                </div>
                <div className="small muted" style={{ marginTop: '0.25rem' }}>{g.subtitle}</div>
              </div>
              <button
                className="small-btn"
                style={{ borderColor: g.color, color: g.color, flexShrink: 0 }}
                disabled={resolved.includes(g.id)}
                onClick={() => showToast(`✅ Action taken for ${g.skill}`, g.id)}
              >
                {resolved.includes(g.id) ? '✓ Done' : (g.severity === 'critical' ? 'Hire' : 'Train')}
              </button>
            </div>

            <div className="prog-bar-wrap">
              <div className="prog-bar" style={{ width: `${g.barWidth}%`, background: g.barColor }} />
            </div>
            <div className="small muted" style={{ marginTop: '0.4rem' }}>{g.barLabel}</div>
          </div>
        ))}
      </div>

      {/* AI recommendation card */}
      {!loading && skillGaps.length > 0 && (
        <div className="card" style={{ marginTop: '1rem' }}>
          <div className="card-title">🤖 AI Recommendations</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {skillGaps.slice(0, 4).map((g, i) => (
              <div key={i} className="flex-center gap-8"
                style={{ padding: '0.5rem 0.75rem', background: 'var(--bg2)', borderRadius: 'var(--r)' }}>
                <span>{g.icon}</span>
                <span className="small" style={{ color: g.color }}>
                  {g.severity === 'critical' ? 'Hire' : 'Train'} {g.skill} specialist ({g.demand} queries affected)
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Toasts */}
      {toasts.map(t => (
        <div key={t.id} className="toast show">{t.msg}</div>
      ))}
    </div>
  );
};

export default SkillGaps;
