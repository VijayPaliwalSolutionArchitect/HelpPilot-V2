import React from 'react';

export default function Navbar({ activeTab, setActiveTab, stats }) {
  const tabs = [
    { id: 'warroom', label: '🚨 Incident War Room', count: stats?.tickets?.by_status?.OPEN || 0 },
    { id: 'runbooks', label: '⚡ DevOps Runbooks', count: stats?.pending_two_man_approvals ? `${stats.pending_two_man_approvals} Req` : null },
    { id: 'helpdesk', label: '💬 Employee Helpdesk', count: null },
    { id: 'security', label: '🛡️ Security & Audits', count: null },
  ];

  return (
    <header className="glass-panel" style={{ margin: '16px 24px', padding: '14px 24px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div style={{
            width: '40px',
            height: '40px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #06b6d4, #2563eb)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 800,
            fontSize: '20px',
            color: '#fff',
            boxShadow: '0 0 15px rgba(6,182,212,0.4)'
          }}>
            HP
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h1 style={{ fontSize: '18px', fontWeight: 700, letterSpacing: '-0.02em', color: '#fff' }}>HelpPilot V2</h1>
              <span className="badge badge-success" style={{ fontSize: '10px' }}>PROD :8095</span>
              <span style={{ fontSize: '11px', color: '#64748b', fontWeight: 500 }}>Two-Man Rule Active</span>
            </div>
            <p style={{ fontSize: '12px', color: '#94a3b8' }}>Autonomous ITSM & DevOps SRE Helpdesk</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '8px' }}>
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '8px 14px',
                  borderRadius: '8px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: isActive ? '1px solid rgba(6, 182, 212, 0.5)' : '1px solid transparent',
                  background: isActive ? 'rgba(6, 182, 212, 0.12)' : 'transparent',
                  color: isActive ? '#38bdf8' : '#94a3b8',
                  transition: 'all 0.15s ease'
                }}
              >
                <span>{tab.label}</span>
                {tab.count !== null && (
                  <span style={{
                    fontSize: '10px',
                    padding: '1px 6px',
                    borderRadius: '10px',
                    background: typeof tab.count === 'string' ? '#f43f5e' : '#334155',
                    color: '#fff',
                    fontWeight: 700
                  }}>
                    {tab.count}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Global SLA & AI Spend Overview */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '12px' }}>
          <div style={{ textAlign: 'right' }}>
            <div style={{ color: '#64748b' }}>AI Spend</div>
            <div style={{ fontWeight: 700, color: '#10b981' }}>${stats?.total_ai_spend_usd?.toFixed(4) || '0.0000'}</div>
          </div>
          <div style={{ height: '24px', width: '1px', background: 'rgba(255,255,255,0.1)' }}></div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ color: '#64748b' }}>P1 SLA Target</div>
            <div style={{ fontWeight: 700, color: '#f43f5e' }}>&lt; 15 min</div>
          </div>
        </div>
      </div>
    </header>
  );
}
