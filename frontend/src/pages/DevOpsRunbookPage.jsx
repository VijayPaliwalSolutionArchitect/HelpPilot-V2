import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function DevOpsRunbookPage({ onRefreshStats }) {
  const [runbooks, setRunbooks] = useState([]);
  const [pendingApprovals, setPendingApprovals] = useState([]);
  const [k8sHealth, setK8sHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  // Execution modal state
  const [selectedRunbook, setSelectedRunbook] = useState(null);
  const [execParams, setExecParams] = useState({});
  const [executing, setExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState(null);

  // Caller identity (can be switched to demonstrate Two-Man rule)
  const [callerRole, setCallerRole] = useState('DEVOPS_ENGINEER');
  const [callerUser, setCallerUser] = useState('devops-eng@shivamitcs.com');

  const fetchData = async () => {
    try {
      setLoading(true);
      const [rbRes, appRes, k8sRes] = await Promise.all([
        axios.get('/api/v1/runbooks'),
        axios.get('/api/v1/runbooks/approvals/pending'),
        axios.get('/api/v1/diagnostics/k8s'),
      ]);
      setRunbooks(rbRes.data);
      setPendingApprovals(appRes.data);
      setK8sHealth(k8sRes.data);
    } catch (err) {
      console.error('Failed to fetch runbook data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleExecute = async () => {
    if (!selectedRunbook) return;
    setExecuting(true);
    setExecutionResult(null);
    try {
      const res = await axios.post(`/api/v1/runbooks/${selectedRunbook.id}/execute`, {
        triggered_by: callerUser,
        caller_role: callerRole,
        parameters: execParams,
      });
      setExecutionResult(res.data);
      fetchData();
      if (onRefreshStats) onRefreshStats();
    } catch (err) {
      alert('Execution request failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setExecuting(false);
    }
  };

  const handleResolveApproval = async (approvalId, decision) => {
    try {
      await axios.post(`/api/v1/runbooks/approvals/${approvalId}/resolve`, {
        decision,
        approver: 'sre-lead@shivamitcs.com',
        approver_role: 'SRE_LEAD',
        reason: decision === 'APPROVED' ? 'Verified root cause in staging first' : 'Safety check rejected',
      });
      fetchData();
      if (onRefreshStats) onRefreshStats();
    } catch (err) {
      alert('Failed to resolve approval: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      {/* Top Banner with Caller Identity Switcher */}
      <div className="glass-panel" style={{ padding: '14px 20px', marginBottom: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h2 style={{ fontSize: '18px', fontWeight: 700, color: '#fff' }}>⚡ DevOps Runbook Automation & Two-Man Approval Gate</h2>
          <p style={{ fontSize: '12px', color: '#94a3b8' }}>Sandboxed execution of infrastructure remediations with cryptographic approval auditing</p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '12px', color: '#94a3b8' }}>Simulated Identity:</span>
          <select
            className="glass-input"
            value={callerRole}
            onChange={(e) => {
              setCallerRole(e.target.value);
              setCallerUser(e.target.value === 'SRE_LEAD' ? 'sre-lead@shivamitcs.com' : 'devops-eng@shivamitcs.com');
            }}
            style={{ fontSize: '12px', padding: '6px 12px' }}
          >
            <option value="DEVOPS_ENGINEER">DevOps Engineer (devops-eng@corp)</option>
            <option value="SRE_LEAD">SRE Lead (sre-lead@corp - Approver)</option>
            <option value="EMPLOYEE">Standard Employee (Read Only)</option>
          </select>
        </div>
      </div>

      {/* Pending Approvals Alert Banner */}
      {pendingApprovals.length > 0 && (
        <div style={{
          background: 'rgba(245, 158, 11, 0.12)',
          border: '1px solid rgba(245, 158, 11, 0.4)',
          borderRadius: '10px',
          padding: '16px 20px',
          marginBottom: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '10px' }}>
            <span style={{ fontSize: '18px' }}>⚠️</span>
            <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#fbbf24' }}>
              Pending Two-Man Rule Approvals ({pendingApprovals.length})
            </h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {pendingApprovals.map((app) => (
              <div key={app.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(0,0,0,0.3)', padding: '10px 14px', borderRadius: '6px' }}>
                <div>
                  <div style={{ fontWeight: 600, fontSize: '13px', color: '#fff' }}>Runbook: {app.runbook_id}</div>
                  <div style={{ fontSize: '11px', color: '#94a3b8' }}>
                    Requested by: <strong>{app.requested_by}</strong> ({app.requested_by_role}) • ID: {app.id}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <button
                    className="btn-primary"
                    style={{ fontSize: '11px', padding: '5px 12px', background: '#10b981' }}
                    onClick={() => handleResolveApproval(app.id, 'APPROVED')}
                  >
                    Approve & Run
                  </button>
                  <button
                    className="btn-danger"
                    style={{ fontSize: '11px', padding: '5px 12px' }}
                    onClick={() => handleResolveApproval(app.id, 'REJECTED')}
                  >
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Grid: Runbooks on Left, Diagnostics on Right */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '20px' }}>
        {/* Runbook Catalog */}
        <div>
          <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#fff', marginBottom: '12px' }}>Available Runbooks</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {runbooks.map((rb) => {
              const requiresTwoMan = rb.requires_approval;
              return (
                <div key={rb.id} className="glass-card" style={{ padding: '16px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <h4 style={{ fontSize: '15px', fontWeight: 600, color: '#fff' }}>{rb.name}</h4>
                        <span className="badge" style={{ background: 'rgba(59,130,246,0.15)', color: '#60a5fa' }}>{rb.category}</span>
                        {requiresTwoMan ? (
                          <span className="badge" style={{ background: 'rgba(244,63,94,0.15)', color: '#f43f5e' }}>🔒 Two-Man Rule</span>
                        ) : (
                          <span className="badge badge-success">⚡ Direct Exec</span>
                        )}
                      </div>
                      <p style={{ fontSize: '12px', color: '#94a3b8', marginTop: '4px' }}>{rb.description}</p>
                    </div>
                    <button
                      className="btn-primary"
                      style={{ fontSize: '12px', padding: '6px 14px' }}
                      onClick={() => {
                        setSelectedRunbook(rb);
                        setExecParams(rb.parameters || {});
                        setExecutionResult(null);
                      }}
                    >
                      Configure & Run
                    </button>
                  </div>
                  <div style={{ display: 'flex', gap: '12px', fontSize: '11px', color: '#64748b' }}>
                    <span>Target: <strong style={{ color: '#cbd5e1' }}>{rb.target_system}</strong></span>
                    <span>Steps: <strong style={{ color: '#cbd5e1' }}>{rb.steps?.length || 0}</strong></span>
                    <span>Timeout: <strong style={{ color: '#cbd5e1' }}>{rb.timeout_seconds}s</strong></span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Live K8s Cluster Health Diagnostics */}
        <div>
          <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#fff', marginBottom: '12px' }}>Cluster Diagnostics</h3>
          <div className="glass-panel" style={{ padding: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <span style={{ fontSize: '13px', fontWeight: 600, color: '#fff' }}>k8s-prod-us-east-1</span>
              <span className="badge badge-success">HEALTHY</span>
            </div>
            {k8sHealth && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ fontSize: '12px', color: '#94a3b8' }}>
                  Nodes: <strong>{k8sHealth.nodes_ready}/{k8sHealth.nodes_total} Ready</strong>
                </div>
                <div style={{ fontSize: '12px', color: '#94a3b8' }}>
                  Memory Utilization: <strong>{k8sHealth.cluster_memory_usage_percent}%</strong>
                </div>
                <div style={{ fontSize: '12px', color: '#94a3b8' }}>
                  CPU Load: <strong>{k8sHealth.cluster_cpu_load_percent}%</strong>
                </div>

                <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '10px', marginTop: '6px' }}>
                  <div style={{ fontSize: '11px', textTransform: 'uppercase', color: '#64748b', fontWeight: 700, marginBottom: '6px' }}>
                    Critical Pod Watch
                  </div>
                  {k8sHealth.critical_pods?.map((pod, idx) => (
                    <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', marginBottom: '4px', fontFamily: 'monospace' }}>
                      <span style={{ color: pod.status === 'CrashLoopBackOff' ? '#f43f5e' : '#34d399' }}>{pod.name}</span>
                      <span style={{ color: '#94a3b8' }}>{pod.restarts} restarts</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Runbook Execution Modal */}
      {selectedRunbook && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.8)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '16px'
        }}>
          <div className="glass-panel" style={{ width: '100%', maxWidth: '640px', padding: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '4px' }}>
              Execute Runbook: {selectedRunbook.name}
            </h3>
            <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '16px' }}>
              Caller: <strong>{callerUser}</strong> ({callerRole})
            </p>

            {/* Execution Result or Form */}
            {executionResult ? (
              <div>
                <div style={{
                  padding: '12px',
                  borderRadius: '8px',
                  background: executionResult.requires_approval ? 'rgba(245, 158, 11, 0.15)' : 'rgba(16, 185, 129, 0.15)',
                  marginBottom: '16px'
                }}>
                  <div style={{ fontWeight: 700, color: executionResult.requires_approval ? '#fbbf24' : '#34d399', fontSize: '14px' }}>
                    {executionResult.requires_approval ? '⏳ Two-Man Approval Required' : '✅ Execution Succeeded'}
                  </div>
                  <div style={{ fontSize: '12px', color: '#cbd5e1', marginTop: '4px' }}>
                    {executionResult.message}
                  </div>
                </div>

                {executionResult.terminal_output && (
                  <div style={{
                    background: '#040711',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '8px',
                    padding: '12px',
                    fontSize: '11px',
                    fontFamily: 'monospace',
                    color: '#38bdf8',
                    maxHeight: '200px',
                    overflowY: 'auto',
                    whiteSpace: 'pre-wrap'
                  }}>
                    {executionResult.terminal_output}
                  </div>
                )}

                <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '16px' }}>
                  <button className="btn-secondary" onClick={() => setSelectedRunbook(null)}>Close</button>
                </div>
              </div>
            ) : (
              <div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '16px' }}>
                  {Object.keys(execParams).map((key) => (
                    <div key={key}>
                      <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>{key}</label>
                      <input
                        className="glass-input"
                        style={{ width: '100%', fontSize: '12px' }}
                        value={execParams[key]}
                        onChange={(e) => setExecParams({ ...execParams, [key]: e.target.value })}
                      />
                    </div>
                  ))}
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                  <button className="btn-secondary" onClick={() => setSelectedRunbook(null)}>Cancel</button>
                  <button className="btn-primary" onClick={handleExecute} disabled={executing}>
                    {executing ? 'Executing...' : 'Trigger Execution'}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
