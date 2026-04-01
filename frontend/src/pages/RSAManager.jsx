import React from 'react';

const RSAManager = () => {
  return (
    <div className="page active" id="page-rsa-manager">
      <div className="page-header">
        <div className="page-title">RSA Key Manager</div>
        <div className="page-sub">Manage encryption keys · RSA-2048 OAEP · SHA-256</div>
      </div>
      <div className="two-col">
        <div>
          <div className="card mb-1">
            <div className="card-title">Key Generation</div>
            <div className="form-group">
              <label className="form-label">KEY SIZE</label>
              <select className="form-input" style={{height:'38px'}}>
                <option>RSA-2048 (Recommended)</option>
                <option>RSA-4096 (High Security)</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">EMPLOYEE ID</label>
              <input className="form-input" placeholder="EMP-001" defaultValue="EMP-042" />
            </div>
            <button className="btn-submit" onClick={() => alert('Keys Generated')}>Generate RSA Key Pair →</button>
          </div>
          <div className="card">
            <div className="card-title">Active Key Registry</div>
            <div style={{display:'flex',flexDirection:'column',gap:'8px'}}>
              <div className="flex-between" style={{padding:'0.5rem',background:'var(--bg2)',borderRadius:'6px',fontSize:'11px'}}>
                <span className="mono">EMP-001 · Alex Chen</span>
                <span style={{color:'var(--accent3)'}}>✓ Active</span>
              </div>
              <div className="flex-between" style={{padding:'0.5rem',background:'var(--bg2)',borderRadius:'6px',fontSize:'11px'}}>
                <span className="mono">EMP-007 · Priya Sharma</span>
                <span style={{color:'var(--accent3)'}}>✓ Active</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RSAManager;
