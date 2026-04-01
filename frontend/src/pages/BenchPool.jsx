import React, { useState } from 'react';

const BENCH_EXPERTS = [
  {
    id: 'ps', initials: 'PS', name: 'Priya Sharma',
    gradient: 'linear-gradient(135deg,var(--accent),var(--accent2))',
    available: true, availLabel: 'Available',
    skills: ['Java', 'Spring', 'APIs', 'Microservices'],
    rating: '4.9★', resolved: 247, load: 45, loadColor: 'var(--accent3)',
  },
  {
    id: 'rk', initials: 'RK', name: 'Ravi Kumar',
    gradient: 'linear-gradient(135deg,#f59e0b,#ef4444)',
    available: false, availLabel: 'High Load',
    skills: ['AWS', 'DevOps', 'K8s', 'CI/CD'],
    rating: '4.7★', resolved: 189, load: 82, loadColor: 'var(--accent5)',
  },
  {
    id: 'am', initials: 'AM', name: 'Anita Mehta',
    gradient: 'linear-gradient(135deg,var(--training),#06b6d4)',
    available: true, availLabel: 'Available',
    skills: ['Python', 'ML', 'Data', 'Pandas'],
    rating: '4.8★', resolved: 134, load: 20, loadColor: 'var(--accent3)',
  },
  {
    id: 'sk', initials: 'SK', name: 'Sanjay Kapoor',
    gradient: 'linear-gradient(135deg,var(--mental),#8b5cf6)',
    available: true, availLabel: 'Available',
    skills: ['Wellness', 'HR', 'Coach', 'CBT'],
    rating: '5.0★', resolved: 98, load: 30, loadColor: 'var(--accent3)',
  },
  {
    id: 'vn', initials: 'VN', name: 'Vikram Nair',
    gradient: 'linear-gradient(135deg,#a78bfa,#ec4899)',
    available: null, availLabel: 'Moderate Load',
    skills: ['React', 'Node', 'GraphQL', 'TypeScript'],
    rating: '4.6★', resolved: 163, load: 65, loadColor: 'var(--accent4)',
  },
  {
    id: 'mj', initials: 'MJ', name: 'Meera Joshi',
    gradient: 'linear-gradient(135deg,#06b6d4,#3b82f6)',
    available: true, availLabel: 'Available',
    skills: ['Azure', 'Cloud', 'Terraform', 'ARM'],
    rating: '4.5★', resolved: 112, load: 15, loadColor: 'var(--accent3)',
  },
  {
    id: 'sr', initials: 'SR', name: 'Sai Reddy',
    gradient: 'linear-gradient(135deg,#f59e0b,#10b981)',
    available: true, availLabel: 'Available',
    skills: ['GCP', 'BigQuery', 'Spark', 'Dataflow'],
    rating: '4.7★', resolved: 87, load: 10, loadColor: 'var(--accent3)',
  },
  {
    id: 'rd', initials: 'RD', name: 'Rohan Das',
    gradient: 'linear-gradient(135deg,#6383ff,#34d399)',
    available: true, availLabel: 'Available',
    skills: ['Docker', 'Linux', 'Bash', 'Monitoring'],
    rating: '4.4★', resolved: 74, load: 25, loadColor: 'var(--accent3)',
  },
];

const availDot = (available) => {
  if (available === true)  return { color: 'var(--accent3)', bg: 'var(--accent3)' };
  if (available === false) return { color: 'var(--accent5)', bg: 'var(--accent5)' };
  return { color: 'var(--accent4)', bg: 'var(--accent4)' };
};

const BenchPool = () => {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');

  const filtered = BENCH_EXPERTS.filter(e => {
    const matchSearch =
      e.name.toLowerCase().includes(search.toLowerCase()) ||
      e.skills.some(s => s.toLowerCase().includes(search.toLowerCase()));
    if (filter === 'available') return matchSearch && e.available === true;
    if (filter === 'busy')      return matchSearch && e.available !== true;
    return matchSearch;
  });

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Bench Employee Pool</div>
        <div className="page-sub">
          {BENCH_EXPERTS.length} employees on bench · AI skill graph active
        </div>
      </div>

      {/* Stats row */}
      <div className="stats-row" style={{ gridTemplateColumns: 'repeat(4,1fr)' }}>
        <div className="stat-card">
          <div className="stat-label">TOTAL ON BENCH</div>
          <div className="stat-value" style={{ color: 'var(--accent)' }}>{BENCH_EXPERTS.length}</div>
          <div className="stat-change muted">Active experts</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">AVAILABLE NOW</div>
          <div className="stat-value" style={{ color: 'var(--accent3)' }}>
            {BENCH_EXPERTS.filter(e => e.available === true).length}
          </div>
          <div className="stat-change stat-up">Ready to assign</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">HIGH LOAD</div>
          <div className="stat-value" style={{ color: 'var(--accent5)' }}>
            {BENCH_EXPERTS.filter(e => e.available === false).length}
          </div>
          <div className="stat-change stat-down">Needs redistribution</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">AVG RATING</div>
          <div className="stat-value" style={{ color: 'var(--accent4)' }}>4.7★</div>
          <div className="stat-change stat-up">↑ Top talent pool</div>
        </div>
      </div>

      {/* Search + filter bar */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '1.25rem', alignItems: 'center' }}>
        <input
          className="form-input"
          style={{ maxWidth: '280px' }}
          placeholder="🔍  Search by name or skill..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        <div className="tabs" style={{ marginBottom: 0, border: 'none', gap: '6px' }}>
          {[['all','All'], ['available','Available'], ['busy','Busy']].map(([val, lbl]) => (
            <button
              key={val}
              className={`small-btn ${filter === val ? 'primary' : ''}`}
              onClick={() => setFilter(val)}
            >
              {lbl}
            </button>
          ))}
        </div>
      </div>

      {/* Cards grid */}
      <div className="bench-grid">
        {filtered.map(e => {
          const dot = availDot(e.available);
          return (
            <div key={e.id} className="bench-card">
              <div className="bench-avatar" style={{ background: e.gradient }}>{e.initials}</div>
              <div className="bench-name">{e.name}</div>
              <div style={{ fontSize: '10px', color: dot.color, marginBottom: '0.4rem' }}>
                <span style={{
                  display: 'inline-block', width: 7, height: 7, borderRadius: '50%',
                  background: dot.bg, marginRight: 4, verticalAlign: 'middle',
                }} />
                {e.availLabel}
              </div>
              <div className="bench-skills">
                {e.skills.map(s => (
                  <span key={s} className="skill-tag">{s}</span>
                ))}
              </div>
              <div className="bench-stats">
                <div className="bench-stat-item">
                  <div className="bench-stat-val" style={{ color: 'var(--accent4)' }}>{e.rating}</div>
                  <div className="bench-stat-lbl">Rating</div>
                </div>
                <div className="bench-stat-item">
                  <div className="bench-stat-val">{e.resolved}</div>
                  <div className="bench-stat-lbl">Resolved</div>
                </div>
                <div className="bench-stat-item">
                  <div className="bench-stat-val" style={{ color: e.loadColor }}>{e.load}%</div>
                  <div className="bench-stat-lbl">Load</div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {filtered.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '2rem', marginTop: '1rem' }}>
          <div className="small muted">No experts match your search.</div>
        </div>
      )}
    </div>
  );
};

export default BenchPool;
