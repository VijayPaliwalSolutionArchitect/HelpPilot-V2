import React, { useState } from 'react';
import axios from 'axios';

export default function EmployeeHelpdeskPage() {
  const [query, setQuery] = useState('');
  const [department, setDepartment] = useState('Engineering');
  const [chatLog, setChatLog] = useState([
    {
      sender: 'ai',
      text: 'Hello! I am your AI IT & DevOps Helpdesk Assistant. Ask me about VPN setup, SSH keys, Kubernetes deployments, database access, or hardware requests.',
      citations: [],
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [securityWarning, setSecurityWarning] = useState(null);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userMessage = { sender: 'user', text: query };
    setChatLog((prev) => [...prev, userMessage]);
    setLoading(true);
    setSecurityWarning(null);

    try {
      const res = await axios.post('/api/v1/chat', {
        user: 'employee@shivamitcs.com',
        query,
        department,
      });

      if (res.data.intent === 'security_refusal') {
        setSecurityWarning('Security Filter Triggered: Command injection or restricted bash pattern intercepted.');
      }

      const aiMessage = {
        sender: 'ai',
        text: res.data.answer,
        citations: res.data.citations || [],
        model_used: res.data.model_used,
        suggested_runbook: res.data.suggested_runbook,
      };

      setChatLog((prev) => [...prev, aiMessage]);
      setQuery('');
    } catch (err) {
      setChatLog((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: 'Error processing your request: ' + (err.response?.data?.detail || err.message),
          citations: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px', maxWidth: '1000px', margin: '0 auto' }}>
      <div style={{ marginBottom: '16px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>💬 Grounded Employee IT Helpdesk</h2>
        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
          Real-time SOP retrieval with verifiable provenance citations and automatic credential redaction
        </p>
      </div>

      {securityWarning && (
        <div style={{
          background: 'rgba(244, 63, 94, 0.15)',
          border: '1px solid rgba(244, 63, 94, 0.4)',
          borderRadius: '8px',
          padding: '10px 14px',
          marginBottom: '12px',
          fontSize: '12px',
          color: '#fb7185'
        }}>
          ⚠️ {securityWarning}
        </div>
      )}

      {/* Chat Messages Container */}
      <div className="glass-panel" style={{ minHeight: '440px', maxHeight: '520px', overflowY: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {chatLog.map((msg, idx) => {
          const isUser = msg.sender === 'user';
          return (
            <div
              key={idx}
              style={{
                alignSelf: isUser ? 'flex-end' : 'flex-start',
                maxWidth: '80%',
              }}
            >
              <div
                style={{
                  padding: '12px 16px',
                  borderRadius: isUser ? '14px 14px 2px 14px' : '14px 14px 14px 2px',
                  background: isUser ? 'linear-gradient(135deg, #06b6d4, #2563eb)' : 'rgba(15, 23, 42, 0.85)',
                  border: isUser ? 'none' : '1px solid rgba(255,255,255,0.08)',
                  color: '#fff',
                  fontSize: '13px',
                  lineHeight: '1.6'
                }}
              >
                <div>{msg.text}</div>

                {/* Citations block */}
                {msg.citations && msg.citations.length > 0 && (
                  <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                    <div style={{ fontSize: '10px', textTransform: 'uppercase', letterSpacing: '0.05em', color: '#38bdf8', fontWeight: 700, marginBottom: '4px' }}>
                      Verified SOP Citations ({msg.citations.length})
                    </div>
                    {msg.citations.map((c, cIdx) => (
                      <div key={cIdx} style={{ fontSize: '11px', color: '#cbd5e1', marginBottom: '4px', background: 'rgba(0,0,0,0.25)', padding: '6px 8px', borderRadius: '4px' }}>
                        <span style={{ fontWeight: 600, color: '#34d399' }}>[{c.source_doc} / {c.section}]</span>: "{c.excerpt}"
                      </div>
                    ))}
                  </div>
                )}

                {/* Model and Runbook Footer */}
                {!isUser && msg.model_used && (
                  <div style={{ marginTop: '6px', fontSize: '10px', color: '#64748b', display: 'flex', justifyContent: 'space-between' }}>
                    <span>Model: {msg.model_used}</span>
                    {msg.suggested_runbook && (
                      <span style={{ color: '#fbbf24' }}>Runbook: {msg.suggested_runbook}</span>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Input box */}
      <form onSubmit={handleSend} style={{ display: 'flex', gap: '10px', marginTop: '14px' }}>
        <input
          className="glass-input"
          style={{ flex: 1, fontSize: '13px' }}
          placeholder="Ask a question (e.g. How do I configure WireGuard VPN on Linux? Or restart pod?)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          disabled={loading}
        />
        <button type="submit" className="btn-primary" disabled={loading} style={{ padding: '0 20px' }}>
          {loading ? 'Searching...' : 'Send'}
        </button>
      </form>
    </div>
  );
}
