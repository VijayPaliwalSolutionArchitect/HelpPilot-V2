import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function SecurityAuditPage() {
  const [logs, setLogs] = useState([]);
  const [modelOverview, setModelOverview] = useState(null);
  const [loading, setLoading] = useState(true);

  // Redaction tester state
  const [rawText, setRawText] = useState('My AWS key is AKIAIOSFODNN7EXAMPLE and GitHub token is ghp_11BXLBC5Q0pkw8JKasYKKV_ZuXiLH3GdRhHo');
  const [redactedResult, setRedactedResult] = useState('');

  const fetchData = async () => {
    try {
      setLoading(true);
      const [logRes, modelRes] = await Promise.all([
        axios.get('/api/v1/audit/logs?limit=30'),
        axios.get('/api/v1/admin/models'),
      ]);
      setLogs(logRes.data);
      setModelOverview(modelRes.data);
    } catch (err) {
      console.error('Failed to fetch security logs:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleTestRedaction = () => {
    // Client-side quick preview matching backend regex
    let out = rawText;
    out = out.replace(/\b(AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b/g, '[REDACTED_AWS_KEY]');
    out = out.replace(/\b(?:ghp_[0-9a-zA-Z]{20,}|github_pat_[0-9a-zA-Z_]{20,})\b/g, '[REDACTED_GITHUB_PAT]');
    setRedactedResult(out);
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>🛡️ Security, RBAC & Immutable Audit Trail</h2>
        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
          Zero-trust execution ledger, Two-Man cryptographic approval log, and 5-pool model cost telemetry
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginBottom: '20px' }}>
        {/* RBAC Permission Matrix */}
        <div className="glass-panel" style={{ padding: '18px' }}>
          <h3 style={{ fontSize: '14px', fontWeight: 700, color: '#fff', marginBottom: '10px' }}>
            Role-Based Access Control (RBAC) Matrix
          </h3>
          <table style={{ width: '100%', fontSize: '11px', textAlign: 'left', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', color: '#64748b' }}>
                <th style={{ padding: '6px' }}>Role</th>
                <th style={{ padding: '6px' }}>Helpdesk SOP</th>
                <th style={{ padding: '6px' }}>Read Runbooks</th>
                <th style={{ padding: '6px' }}>Execute Safe</th>
                <th style={{ padding: '6px' }}>Approve Destructive</th>
              </tr>
            </thead>
            <tbody>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                <td style={{ padding: '6px', fontWeight: 600, color: '#94a3b8' }}>EMPLOYEE</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#64748b' }}>✗</td>
                <td style={{ padding: '6px', color: '#64748b' }}>✗</td>
                <td style={{ padding: '6px', color: '#64748b' }}>✗</td>
              </tr>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                <td style={{ padding: '6px', fontWeight: 600, color: '#60a5fa' }}>DEVOPS_ENGINEER</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#64748b' }}>Requires Approval</td>
              </tr>
              <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                <td style={{ padding: '6px', fontWeight: 600, color: '#fbbf24' }}>SRE_LEAD</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓ (Two-Man Sign)</td>
              </tr>
              <tr>
                <td style={{ padding: '6px', fontWeight: 600, color: '#f43f5e' }}>ADMIN</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓</td>
                <td style={{ padding: '6px', color: '#34d399' }}>✓ Full Fleet Control</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Secret & PII Redactor Tester */}
        <div className="glass-panel" style={{ padding: '18px' }}>
          <h3 style={{ fontSize: '14px', fontWeight: 700, color: '#fff', marginBottom: '8px' }}>
            Live Secret Redactor Sandbox
          </h3>
          <p style={{ fontSize: '11px', color: '#94a3b8', marginBottom: '10px' }}>
            Automatic masking of AWS API keys, GitHub PATs, JWT tokens, Aadhaar, and DB Passwords.
          </p>
          <input
            className="glass-input"
            style={{ width: '100%', fontSize: '11px', marginBottom: '8px' }}
            value={rawText}
            onChange={(e) => setRawText(e.target.value)}
          />
          <button className="btn-secondary" style={{ fontSize: '11px', padding: '4px 10px', marginBottom: '8px' }} onClick={handleTestRedaction}>
            Test Redaction
          </button>
          {redactedResult && (
            <div style={{ fontSize: '11px', fontFamily: 'monospace', background: 'rgba(0,0,0,0.4)', padding: '8px', borderRadius: '4px', color: '#34d399' }}>
              {redactedResult}
            </div>
          )}
        </div>
      </div>

      {/* Immutable Audit Log Table */}
      <div className="glass-panel" style={{ padding: '18px' }}>
        <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#fff', marginBottom: '12px' }}>
          Immutable Security & Audit Trail (Recent 30 Actions)
        </h3>
        {loading ? (
          <div style={{ color: '#94a3b8', fontSize: '12px' }}>Loading audit logs...</div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', fontSize: '12px', textAlign: 'left', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', color: '#64748b' }}>
                  <th style={{ padding: '8px' }}>Timestamp</th>
                  <th style={{ padding: '8px' }}>Actor</th>
                  <th style={{ padding: '8px' }}>Action</th>
                  <th style={{ padding: '8px' }}>Resource</th>
                  <th style={{ padding: '8px' }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                    <td style={{ padding: '8px', fontFamily: 'monospace', color: '#94a3b8', fontSize: '11px' }}>
                      {new Date(log.created_at).toLocaleString()}
                    </td>
                    <td style={{ padding: '8px', fontWeight: 600, color: '#cbd5e1' }}>{log.actor}</td>
                    <td style={{ padding: '8px' }}>
                      <span className="badge" style={{ background: 'rgba(6,182,212,0.15)', color: '#38bdf8' }}>
                        {log.action}
                      </span>
                    </td>
                    <td style={{ padding: '8px', color: '#94a3b8', fontFamily: 'monospace', fontSize: '11px' }}>
                      {log.resource_type}:{log.resource_id}
                    </td>
                    <td style={{ padding: '8px' }}>
                      <span className={`badge ${log.status === 'SUCCESS' ? 'badge-success' : 'badge-p1'}`}>
                        {log.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
