import React from 'react';

// Each role maps to an array of SECTIONS, each section has a label + items array
const NAV = {
  employee: [
    {
      label: 'My Portal',
      items: [
        { id: 'dashboard',   icon: '📋', label: 'Dashboard' },
        { id: 'raise-query', icon: '✏️', label: 'Raise Query' },
        { id: 'my-queries',  icon: '📁', label: 'My Queries', badge: '8' },
        { id: 'chat',        icon: '💬', label: 'Secure Chat' },
      ],
    },
  ],
  bench: [
    {
      label: 'Expert Tools',
      items: [
        { id: 'bench-dashboard', icon: '📋', label: 'Dashboard' },
        { id: 'assigned',        icon: '📥', label: 'Assigned Queries', badge: '5' },
        { id: 'chat',            icon: '💬', label: 'Secure Chat' },
      ],
    },
  ],
  hr: [
    {
      label: 'Management',
      items: [
        { id: 'analytics',  icon: '📊', label: 'Analytics' },
        { id: 'bench-pool', icon: '👥', label: 'Bench Pool' },
        { id: 'skill-gaps', icon: '🔍', label: 'Skill Gaps' },
      ],
    },
  ],
  admin: [
    {
      label: 'Management',
      items: [
        { id: 'analytics',  icon: '📊', label: 'Analytics' },
        { id: 'bench-pool', icon: '👥', label: 'Bench Pool' },
        { id: 'skill-gaps', icon: '🔍', label: 'Skill Gaps' },
      ],
    },
    {
      label: 'System',
      items: [
        { id: 'rsa-manager',  icon: '🔐', label: 'RSA Key Manager' },
        { id: 'audit-logs',   icon: '📜', label: 'Audit Logs' },
        { id: 'escalations',  icon: '🚨', label: 'Escalations', badge: '1' },
      ],
    },
  ],
};

const Sidebar = ({ role, currentPage, onNavigate }) => {
  const sections = NAV[role] || NAV.employee;

  return (
    <div id="sidebar">
      {sections.map((section, si) => (
        <div className="nav-section" key={si}>
          <div className="nav-section-label">{section.label}</div>
          {section.items.map(item => (
            <div
              key={item.id}
              className={`nav-item ${currentPage === item.id ? 'active' : ''}`}
              onClick={() => onNavigate(item.id)}
            >
              <span>{item.icon}</span>
              {item.label}
              {item.badge && <span className="nav-badge">{item.badge}</span>}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
};

export default Sidebar;
