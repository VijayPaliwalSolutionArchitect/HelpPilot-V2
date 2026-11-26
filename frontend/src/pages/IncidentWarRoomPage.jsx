import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function IncidentWarRoomPage({ onRefreshStats }) {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterPriority, setFilterPriority] = useState('ALL');
  const [filterStatus, setFilterStatus] = useState('ALL');
  
  // New Ticket Form State
  const [showModal, setShowModal] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [requester, setRequester] = useState('devops-lead@shivamitcs.com');
  const [department, setDepartment] = useState('Engineering');
  const [overridePriority, setOverridePriority] = useState('');
  const [submitting, setSubmitting] = useState(false);

  // Resolution Modal State
  const [resolvingTicket, setResolvingTicket] = useState(null);
  const [resolutionStatus, setResolutionStatus] = useState('RESOLVED');
  const [rootCause, setRootCause] = useState('');
  const [resolutionNotes, setResolutionNotes] = useState('');

  const fetchTickets = async () => {
    try {
      setLoading(true);
      const params = {};
      if (filterPriority !== 'ALL') params.priority = filterPriority;
      if (filterStatus !== 'ALL') params.status = filterStatus;
      const res = await axios.get('/api/v1/tickets', { params });
      setTickets(res.data);
    } catch (err) {
      console.error('Failed to fetch tickets:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTickets();
  }, [filterPriority, filterStatus]);

  const handleCreateTicket = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await axios.post('/api/v1/tickets', {
        title,
        description,
        requester,
        department,
        override_priority: overridePriority || undefined,
      });
      setShowModal(false);
      setTitle('');
      setDescription('');
      fetchTickets();
      if (onRefreshStats) onRefreshStats();
    } catch (err) {
      alert('Failed to trigger ticket: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSubmitting(false);
    }
  };

  const handleUpdateStatus = async (e) => {
    e.preventDefault();
    if (!resolvingTicket) return;
    try {
      await axios.patch(`/api/v1/tickets/${resolvingTicket.id}`, {
        status: resolutionStatus,
        root_cause: rootCause || undefined,
        resolution_notes: resolutionNotes || undefined,
      });
      setResolvingTicket(null);
      setRootCause('');
      setResolutionNotes('');
      fetchTickets();
      if (onRefreshStats) onRefreshStats();
    } catch (err) {
      alert('Failed to update ticket: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      {/* Top action bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>🚨 Live Incident War Room</h2>
          <p style={{ fontSize: '13px', color: '#94a3b8' }}>Real-time ITIL P1–P4 Incident Triage with Automated PagerDuty Escalation</p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <select
            className="glass-input"
            value={filterPriority}
            onChange={(e) => setFilterPriority(e.target.value)}
            style={{ fontSize: '12px', padding: '6px 12px' }}
          >
            <option value="ALL">All Priorities</option>
            <option value="P1">P1 Critical</option>
            <option value="P2">P2 High</option>
            <option value="P3">P3 Medium</option>
            <option value="P4">P4 Low</option>
          </select>
          <select
            className="glass-input"
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            style={{ fontSize: '12px', padding: '6px 12px' }}
          >
            <option value="ALL">All Statuses</option>
            <option value="OPEN">OPEN</option>
            <option value="INVESTIGATING">INVESTIGATING</option>
            <option value="MITIGATING">MITIGATING</option>
            <option value="RESOLVED">RESOLVED</option>
          </select>
          <button className="btn-primary" onClick={() => setShowModal(true)}>
            + Trigger Incident
          </button>
        </div>
      </div>

      {/* Tickets List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {loading ? (
          <div className="glass-panel" style={{ padding: '32px', textAlign: 'center', color: '#94a3b8' }}>
            Loading live war-room telemetry...
          </div>
        ) : tickets.length === 0 ? (
          <div className="glass-panel" style={{ padding: '48px', textAlign: 'center' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>🟢</div>
            <h3 style={{ fontSize: '16px', fontWeight: 600 }}>All Systems Nominal</h3>
            <p style={{ fontSize: '13px', color: '#64748b' }}>No active incident tickets match the selected filter criteria.</p>
          </div>
        ) : (
          tickets.map((t) => {
            const isP1 = t.priority === 'P1';
            const isP2 = t.priority === 'P2';
            return (
              <div
                key={t.id}
                className="glass-card"
                style={{
                  padding: '18px',
                  borderLeft: isP1 ? '4px solid #f43f5e' : isP2 ? '4px solid #f59e0b' : '4px solid #3b82f6',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '16px'
                }}
              >
                <div style={{ flex: 1, minWidth: '300px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                    <span className={`badge ${isP1 ? 'badge-p1' : isP2 ? 'badge-p2' : 'badge-p3'}`}>
                      {t.priority}
                    </span>
                    <span style={{ fontSize: '12px', fontFamily: 'monospace', color: '#64748b' }}>{t.id}</span>
                    <span className="badge" style={{ background: 'rgba(255,255,255,0.06)', color: '#cbd5e1' }}>
                      {t.status}
                    </span>
                    {t.war_room_channel && (
                      <span className="badge" style={{ background: 'rgba(244, 63, 94, 0.2)', color: '#f43f5e' }}>
                        📡 {t.war_room_channel}
                      </span>
                    )}
                  </div>
                  <h3 style={{ fontSize: '16px', fontWeight: 600, color: '#fff', marginBottom: '4px' }}>
                    {t.title}
                  </h3>
                  <p style={{ fontSize: '13px', color: '#94a3b8', marginBottom: '8px' }}>
                    {t.description}
                  </p>
                  <div style={{ display: 'flex', gap: '16px', fontSize: '11px', color: '#64748b' }}>
                    <span>Requester: <strong style={{ color: '#cbd5e1' }}>{t.requester}</strong></span>
                    <span>Assigned: <strong style={{ color: '#cbd5e1' }}>{t.assigned_team}</strong></span>
                    <span>SLA Deadline: <strong style={{ color: isP1 ? '#f43f5e' : '#cbd5e1' }}>{new Date(t.sla_deadline).toLocaleTimeString()}</strong></span>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <button
                    className="btn-secondary"
                    style={{ fontSize: '12px', padding: '6px 12px' }}
                    onClick={() => {
                      setResolvingTicket(t);
                      setResolutionStatus(t.status === 'OPEN' ? 'INVESTIGATING' : 'RESOLVED');
                    }}
                  >
                    Triage / Update
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* New Incident Modal */}
      {showModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.75)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '16px'
        }}>
          <div className="glass-panel" style={{ width: '100%', maxWidth: '520px', padding: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '6px' }}>🚨 Trigger Incident or Ticket</h3>
            <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '16px' }}>
              The system classifies severity via ITIL keyword heuristics and dispatches PagerDuty pages.
            </p>
            <form onSubmit={handleCreateTicket} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Incident Title</label>
                <input
                  className="glass-input"
                  style={{ width: '100%' }}
                  placeholder="e.g. Production Payment Gateway 502 Outage"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                />
              </div>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Detailed Description</label>
                <textarea
                  className="glass-input"
                  rows={4}
                  style={{ width: '100%', resize: 'vertical' }}
                  placeholder="Describe symptoms, impacted nodes, error rates, and user blast radius..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  required
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Requester</label>
                  <input
                    className="glass-input"
                    style={{ width: '100%' }}
                    value={requester}
                    onChange={(e) => setRequester(e.target.value)}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Override Priority (Optional)</label>
                  <select
                    className="glass-input"
                    style={{ width: '100%' }}
                    value={overridePriority}
                    onChange={(e) => setOverridePriority(e.target.value)}
                  >
                    <option value="">Auto-Detect via ITIL</option>
                    <option value="P1">P1 - Critical</option>
                    <option value="P2">P2 - High</option>
                    <option value="P3">P3 - Medium</option>
                    <option value="P4">P4 - Low</option>
                  </select>
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '12px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? 'Dispatching...' : 'Dispatch Incident'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Triage / Resolution Modal */}
      {resolvingTicket && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.75)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '16px'
        }}>
          <div className="glass-panel" style={{ width: '100%', maxWidth: '500px', padding: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '6px' }}>Incident Triage: {resolvingTicket.id}</h3>
            <p style={{ fontSize: '13px', color: '#cbd5e1', marginBottom: '16px' }}>{resolvingTicket.title}</p>
            <form onSubmit={handleUpdateStatus} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Transition Status</label>
                <select
                  className="glass-input"
                  style={{ width: '100%' }}
                  value={resolutionStatus}
                  onChange={(e) => setResolutionStatus(e.target.value)}
                >
                  <option value="INVESTIGATING">INVESTIGATING</option>
                  <option value="MITIGATING">MITIGATING</option>
                  <option value="RESOLVED">RESOLVED</option>
                  <option value="CLOSED">CLOSED</option>
                </select>
              </div>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Root Cause Diagnosis</label>
                <input
                  className="glass-input"
                  style={{ width: '100%' }}
                  placeholder="e.g. Memory leak in auth-service worker causing OOMKilled"
                  value={rootCause}
                  onChange={(e) => setRootCause(e.target.value)}
                />
              </div>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Resolution Notes / Post-Mortem</label>
                <textarea
                  className="glass-input"
                  rows={3}
                  style={{ width: '100%' }}
                  placeholder="Steps taken to restore traffic and permanent preventative actions..."
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                />
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '12px' }}>
                <button type="button" className="btn-secondary" onClick={() => setResolvingTicket(null)}>Cancel</button>
                <button type="submit" className="btn-primary">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
