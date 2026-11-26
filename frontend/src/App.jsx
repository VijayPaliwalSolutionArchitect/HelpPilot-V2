import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Navbar from './components/Navbar';
import IncidentWarRoomPage from './pages/IncidentWarRoomPage';
import DevOpsRunbookPage from './pages/DevOpsRunbookPage';
import EmployeeHelpdeskPage from './pages/EmployeeHelpdeskPage';
import SecurityAuditPage from './pages/SecurityAuditPage';

export default function App() {
  const [activeTab, setActiveTab] = useState('warroom');
  const [stats, setStats] = useState(null);

  const fetchStats = async () => {
    try {
      const res = await axios.get('/api/v1/admin/stats');
      setStats(res.data);
    } catch (err) {
      console.error('Failed to fetch admin stats:', err);
    }
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} stats={stats} />

      <main style={{ flex: 1 }}>
        {activeTab === 'warroom' && <IncidentWarRoomPage onRefreshStats={fetchStats} />}
        {activeTab === 'runbooks' && <DevOpsRunbookPage onRefreshStats={fetchStats} />}
        {activeTab === 'helpdesk' && <EmployeeHelpdeskPage />}
        {activeTab === 'security' && <SecurityAuditPage />}
      </main>

      <footer style={{
        padding: '16px 24px',
        borderTop: '1px solid rgba(255,255,255,0.06)',
        display: 'flex',
        justifyContent: 'space-between',
        fontSize: '11px',
        color: '#64748b'
      }}>
        <div>HelpPilot V2 • Shivam ITCS Autonomous AI Fleet • Port 8095</div>
        <div>Two-Man Rule Guard: <span style={{ color: '#10b981' }}>ENFORCED</span> • Grounded SOP citations: <span style={{ color: '#38bdf8' }}>ACTIVE</span></div>
      </footer>
    </div>
  );
}
