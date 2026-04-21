import React from 'react';

// Each role maps to an array of SECTIONS, each section has a label + items array
const NAV = {
  employee: [
    {
      label: 'My Portal',
      items: [
        { id: 'dashboard',   icon: '📋', label: 'Dashboard' },
        { id: 'raise-query', icon: '✏️', label: 'Raise Query' },
        { id: 'my-queries',  icon: '📁', label: 'My Queries',  badgeKey: 'myQueries' },
        { id: 'chat',        icon: '💬', label: 'Secure Chat' },
      ],
    },
  ],
  bench: [
    {
      label: 'Expert Tools',
      items: [
        { id: 'bench-dashboard', icon: '📋', label: 'Dashboard' },
        { id: 'assigned',        icon: '📥', label: 'Assigned Queries', badgeKey: 'assigned' },
        { id: 'chat',            icon: '💬', label: 'Secure Chat' },
      ],
    },
  ],
  hr: [
    {
      label: 'Management',
      items: [
        { id: 'analytics',        icon: '📊', label: 'Analytics' },
        { id: 'bench-pool',       icon: '👥', label: 'Bench Pool' },
        { id: 'project-pipeline', icon: '🏗️', label: 'Project Pipeline' },
        { id: 'skill-gaps',       icon: '🔍', label: 'Skill Gaps' },
        { id: 'escalations',      icon: '🚨', label: 'Escalations',     badgeKey: 'escalations' },
        { id: 'user-mgmt',        icon: '👤', label: 'User Management' },
      ],
    },
  ],
  admin: [
    {
      label: 'Management',
      items: [
        { id: 'analytics',        icon: '📊', label: 'Analytics' },
        { id: 'bench-pool',       icon: '👥', label: 'Bench Pool' },
        { id: 'project-pipeline', icon: '🏗️', label: 'Project Pipeline' },
        { id: 'skill-gaps',       icon: '🔍', label: 'Skill Gaps' },
        { id: 'user-mgmt',        icon: '👤', label: 'User Management' },
      ],
    },
    {
      label: 'System',
      items: [
        { id: 'rsa-manager',  icon: '🔐', label: 'RSA Key Manager' },
        { id: 'audit-logs',   icon: '📜', label: 'Audit Logs' },
        { id: 'escalations',  icon: '🚨', label: 'Escalations', badgeKey: 'escalations' },
      ],
    },
  ],
};

const Sidebar = ({ role, currentPage, onNavigate, counts = {} }) => {
  const sections = NAV[role] || NAV.employee;

  return (
    <div id="sidebar">
      {sections.map((section, si) => (
        <div className="nav-section" key={si}>
          <div className="nav-section-label">{section.label}</div>
          {section.items.map(item => {
            const liveCount = item.badgeKey ? (counts[item.badgeKey] || 0) : 0;
            return (
              <div
                key={item.id}
                className={`nav-item ${currentPage === item.id ? 'active' : ''}`}
                onClick={() => onNavigate(item.id)}
              >
                <span>{item.icon}</span>
                {item.label}
                {liveCount > 0 && (
                  <span className="nav-badge">{liveCount}</span>
                )}
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
};

export default Sidebar;
