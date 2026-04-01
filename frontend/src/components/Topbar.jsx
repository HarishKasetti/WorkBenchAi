import React, { useState } from 'react';

const Topbar = ({ role, onLogout, user }) => {
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const getBadgeClass = (r) => {
    switch (r) {
      case 'employee': return 'badge-employee';
      case 'bench': return 'badge-bench';
      case 'admin': return 'badge-admin';
      case 'hr': return 'badge-hr';
      default: return 'badge-employee';
    }
  };

  const getLabel = (r) => {
    switch (r) {
      case 'employee': return 'EMPLOYEE';
      case 'bench': return 'BENCH EXPERT';
      case 'admin': return 'ADMIN';
      case 'hr': return 'HR MANAGER';
      default: return 'EMPLOYEE';
    }
  };

  return (
    <div id="topbar">
      <div className="tb-left">
        <div className="logo-icon" style={{width:'30px',height:'30px',fontSize:'14px',borderRadius:'8px'}}>🤖</div>
        <div className="tb-logo">BenchAI</div>
        <div className={`tb-role-badge ${getBadgeClass(role)}`}>{getLabel(role)}</div>
      </div>
      <div className="tb-right">
        <div className="tb-enc-badge">🔐 RSA-2048 · ACTIVE</div>
        <div className="tb-user">{user ? user.name : 'Alex Chen'}</div>
        <div style={{position: 'relative'}}>
          <div className="tb-avatar" onClick={() => setDropdownOpen(!dropdownOpen)} style={{cursor: 'pointer'}} title="Toggle Menu">{user ? user.name.split(' ').map(n=>n[0]).join('') : 'AC'}</div>
          {dropdownOpen && (
            <div style={{position: 'absolute', top: '100%', right: 0, marginTop: '8px', background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: '8px', padding: '8px', boxShadow: '0 4px 12px rgba(0,0,0,0.5)', zIndex: 100, minWidth: '120px'}}>
              <button 
                onClick={onLogout} 
                style={{background:'transparent', border:'none', color:'var(--text2)', padding:'6px 12px', cursor:'pointer', fontSize:'12px', display:'flex', alignItems:'center', gap:'6px', width: '100%', textAlign: 'left'}}
                onMouseEnter={(e) => e.target.style.color = 'var(--text)'}
                onMouseLeave={(e) => e.target.style.color = 'var(--text2)'}
              >
                <span>⏏️</span> Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Topbar;
