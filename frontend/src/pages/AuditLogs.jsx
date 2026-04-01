import React from 'react';

const AuditLogs = () => {
  return (
    <div className="page active" id="page-audit-logs">
      <div className="page-header">
        <div className="page-title">Encrypted Audit Logs</div>
        <div className="page-sub">Tamper-proof logs · AES encrypted · HMAC-SHA256 signed</div>
      </div>
      <div className="alert-banner alert-success" style={{marginBottom:'1rem', padding:'0.75rem', borderRadius:'var(--r)', display:'flex', alignItems:'center', gap:'10px', background:'rgba(52,211,153,0.1)', border:'1px solid rgba(52,211,153,0.2)', color:'var(--accent3)'}}>
        🔐 All 1,247 log entries verified · No tampering detected · HMAC integrity: 100%
      </div>
      <div className="card">
        <div className="card-title">Recent Log Entries</div>
        <div style={{fontFamily:'var(--mono)',fontSize:'10px',display:'flex',flexDirection:'column',gap:'8px'}}>
          <div style={{padding:'0.6rem',background:'var(--bg)',borderRadius:'6px',borderLeft:'3px solid var(--accent3)'}}>
            <div style={{color:'var(--text3)'}}>2026-03-29 14:32:18 UTC</div>
            <div style={{color:'var(--accent3)'}}>ACTION: QUERY_RESOLVED · QID: Q-4471 · EMP: [hashed] · BENCH: EMP-007</div>
            <div style={{color:'var(--text3)'}}>HMAC: a3f8c291e74b2d9f... ✓ VERIFIED</div>
          </div>
          <div style={{padding:'0.6rem',background:'var(--bg)',borderRadius:'6px',borderLeft:'3px solid var(--accent)'}}>
            <div style={{color:'var(--text3)'}}>2026-03-29 13:58:04 UTC</div>
            <div style={{color:'var(--accent)'}}>ACTION: QUERY_ASSIGNED · QID: Q-4470 · AI_CONFIDENCE: 94.2% · BENCH: EMP-007</div>
            <div style={{color:'var(--text3)'}}>HMAC: 9e3b7f1c85d4a2... ✓ VERIFIED</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AuditLogs;
