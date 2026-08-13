import React, { useEffect, useState } from 'react';
import { Shield, MessageSquare, CheckCircle, XCircle, Bot, Send, RefreshCw, Clock, User } from 'lucide-react';

export default function StaffDashboard({ staffUsername }) {
  const [cases, setCases] = useState([]);
  const [selectedCase, setSelectedCase] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [copilotInput, setCopilotInput] = useState('');
  const [copilotReply, setCopilotReply] = useState('');
  const [copilotLoading, setCopilotLoading] = useState(false);

  const fetchCases = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://127.0.0.1:8000/api/staff/cases');
      const data = await res.json();
      setCases(data.cases || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async (caseId) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/staff/cases/${caseId}/history`);
      const data = await res.json();
      setHistory(data.history || []);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSelectCase = (c) => {
    setSelectedCase(c);
    fetchHistory(c.case_id);
  };

  const handleDirectAction = async (decision, orderId) => {
    if (!selectedCase) return;
    const note = prompt(`Enter staff note for ${decision} decision:`, `Staff reviewed and decision set to ${decision}`);
    if (note === null) return;

    try {
      const res = await fetch('http://127.0.0.1:8000/api/staff/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          case_id: selectedCase.case_id,
          order_id: orderId || '002',
          staff_username: staffUsername,
          decision: decision,
          reason_or_note: note
        })
      });

      const data = await res.json();
      alert(data.result);
      fetchCases();
      fetchHistory(selectedCase.case_id);
    } catch (err) {
      alert('Error executing staff action: ' + err.message);
    }
  };

  const handleCopilotSend = async () => {
    if (!copilotInput.trim() || copilotLoading) return;
    const msg = copilotInput;
    setCopilotInput('');
    setCopilotLoading(true);
    setCopilotReply('');

    try {
      const res = await fetch('http://127.0.0.1:8000/api/staff/copilot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          staff_username: staffUsername,
          message: msg
        })
      });

      const data = await res.json();
      setCopilotReply(data.reply);
      fetchCases();
      if (selectedCase) fetchHistory(selectedCase.case_id);
    } catch (err) {
      setCopilotReply('Error executing Co-Pilot command.');
    } finally {
      setCopilotLoading(false);
    }
  };

  useEffect(() => {
    fetchCases();
  }, []);

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 400px', gap: '24px' }}>
      {/* Left Column: Cases Queue & Transcript Inspector */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
            <h2 className="section-title" style={{ margin: 0 }}>Active Escalated Tickets</h2>
            <button onClick={fetchCases} className="filter-pill" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <RefreshCw size={14} /> Refresh Queue
            </button>
          </div>

          {loading ? (
            <p style={{ color: 'var(--text-muted)' }}>Loading tickets...</p>
          ) : cases.length === 0 ? (
            <p style={{ color: 'var(--text-muted)' }}>No active support cases found.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {cases.map((c) => (
                <div
                  key={c.case_id}
                  onClick={() => handleSelectCase(c)}
                  style={{
                    padding: '16px', borderRadius: 'var(--radius-md)',
                    border: selectedCase?.case_id === c.case_id ? '2px solid var(--primary-blue)' : '1px solid var(--border-subtle)',
                    background: selectedCase?.case_id === c.case_id ? '#f0f7ff' : '#ffffff',
                    cursor: 'pointer', transition: 'all 0.2s ease'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <span style={{ fontSize: '13px', fontWeight: 700, color: 'var(--primary-blue)' }}>{c.case_id}</span>
                    <span className={`badge ${c.status === 'RESOLVED' ? 'badge-resolved' : 'badge-escalated'}`}>{c.status}</span>
                  </div>
                  <div style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>User: {c.username} | Intent: {c.intent}</div>
                  <div style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Summary: {c.summary}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '6px' }}>Created: {c.created_at}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Selected Case Chat Transcript Viewer */}
        {selectedCase && (
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
              <div>
                <h3 style={{ fontSize: '16px', fontWeight: 700 }}>Transcript Inspector — Ticket #{selectedCase.case_id}</h3>
                <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Customer: {selectedCase.username}</p>
              </div>

              {selectedCase.status !== 'RESOLVED' && (
                <div style={{ display: 'flex', gap: '8px' }}>
                  <button
                    onClick={() => handleDirectAction('APPROVE', '002')}
                    style={{ padding: '6px 14px', borderRadius: 'var(--radius-pill)', background: '#10b981', color: 'white', fontSize: '12px', fontWeight: 600 }}
                  >
                    Approve Refund
                  </button>
                  <button
                    onClick={() => handleDirectAction('REJECT', '001')}
                    style={{ padding: '6px 14px', borderRadius: 'var(--radius-pill)', background: '#ef4444', color: 'white', fontSize: '12px', fontWeight: 600 }}
                  >
                    Reject Refund
                  </button>
                </div>
              )}
            </div>

            <div style={{ maxHeight: '300px', overflowY: 'auto', background: '#f8fafc', padding: '16px', borderRadius: 'var(--radius-md)', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {history.length === 0 ? (
                <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>No messages recorded in transcript.</p>
              ) : (
                history.map((h, i) => (
                  <div key={i} style={{ fontSize: '13px', padding: '10px 14px', borderRadius: '8px', background: h.sender === 'staff' ? '#e0e7ff' : '#ffffff', border: '1px solid #e2e8f0' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', marginBottom: '4px' }}>
                      <span>{h.sender.toUpperCase()}</span>
                      <span>{h.timestamp}</span>
                    </div>
                    <div>{h.content}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>

      {/* Right Column: Staff AI Co-Pilot Panel */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', height: 'fit-content' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '16px' }}>
          <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: '#e0e7ff', color: 'var(--primary-blue)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Shield size={20} />
          </div>
          <div>
            <h3 style={{ fontSize: '16px', fontWeight: 700 }}>Staff AI Co-Pilot</h3>
            <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Natural Language Command Assistant</p>
          </div>
        </div>

        <p style={{ fontSize: '13px', color: 'var(--text-muted)', marginBottom: '16px' }}>
          Instruct your AI assistant to execute decisions directly in the database and transcript.
        </p>

        {copilotReply && (
          <div style={{ padding: '12px 16px', background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: 'var(--radius-md)', fontSize: '13px', color: '#1e40af', marginBottom: '16px', whiteSpace: 'pre-wrap' }}>
            <strong>Co-Pilot Response:</strong><br />{copilotReply}
          </div>
        )}

        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <textarea
            rows={4}
            value={copilotInput}
            onChange={(e) => setCopilotInput(e.target.value)}
            placeholder={selectedCase ? `e.g. Approve refund for order 002 under case ${selectedCase.case_id}` : "Type staff instruction..."}
            style={{ width: '100%', padding: '12px', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)', outline: 'none', fontSize: '13px', background: '#f8fafc' }}
          />

          <button
            onClick={handleCopilotSend}
            disabled={copilotLoading}
            className="send-btn"
            style={{ width: '100%', justifyContent: 'center' }}
          >
            {copilotLoading ? 'Executing...' : 'Execute Co-Pilot Instruction'} <Send size={14} />
          </button>
        </div>

        {selectedCase && (
          <div style={{ marginTop: '20px', paddingTop: '16px', borderTop: '1px solid var(--border-subtle)' }}>
            <p style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '8px' }}>Suggested Co-Pilot Prompts:</p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              <button
                onClick={() => setCopilotInput(`Approve refund for order 002 under case ${selectedCase.case_id}`)}
                className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}
              >
                ✅ Approve refund for {selectedCase.case_id}
              </button>
              <button
                onClick={() => setCopilotInput(`Reject refund for order 001 under case ${selectedCase.case_id} because defect was customer caused`)}
                className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}
              >
                ❌ Reject refund for {selectedCase.case_id}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
