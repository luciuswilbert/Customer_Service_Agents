import React, { useEffect, useState } from 'react';
import { Shield, CheckCircle, XCircle, Send, RefreshCw, Info } from 'lucide-react';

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
    setCopilotReply('');
    setCopilotInput('');
    fetchHistory(c.case_id);
  };

  // Extract order ID from case summary or transcript
  const extractOrderId = (summary) => {
    if (!summary) return null;
    const match = summary.match(/order\s+#?(\d+)/i);
    return match ? match[1].padStart(3, '0') : null;
  };

  // Build context-injected message for Co-Pilot
  const buildCopilotMessage = (instruction) => {
    if (!selectedCase) return instruction;
    const orderId = extractOrderId(selectedCase.summary)
      || history.map(h => h.content).join(' ').match(/order\s+#?(\d+)/i)?.[1]?.padStart(3, '0');
    const orderContext = orderId ? `, order ${orderId}` : '';
    return `[Context: case ${selectedCase.case_id}${orderContext}, customer ${selectedCase.username}] ${instruction}`;
  };

  const handleCopilotSend = async () => {
    if (!copilotInput.trim() || copilotLoading) return;
    const msg = buildCopilotMessage(copilotInput);
    setCopilotInput('');
    setCopilotLoading(true);
    setCopilotReply('');

    try {
      const res = await fetch('http://127.0.0.1:8000/api/staff/copilot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ staff_username: staffUsername, message: msg })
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

  const handleDirectAction = async (decision, orderId) => {
    if (!selectedCase) return;
    const note = prompt(`Enter note for ${decision} decision:`, `Staff reviewed and decision is ${decision}`);
    if (note === null) return;

    try {
      const res = await fetch('http://127.0.0.1:8000/api/staff/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          case_id: selectedCase.case_id,
          order_id: orderId,
          staff_username: staffUsername,
          decision,
          reason_or_note: note
        })
      });
      const data = await res.json();
      alert(data.result);
      fetchCases();
      fetchHistory(selectedCase.case_id);
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  useEffect(() => { fetchCases(); }, []);

  const activeCaseOrderId = selectedCase
    ? (extractOrderId(selectedCase.summary)
      || history.map(h => h.content).join(' ').match(/order\s+#?(\d+)/i)?.[1]?.padStart(3, '0'))
    : null;

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 400px', gap: '24px' }}>

      {/* ── Left Column ── */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>

        {/* Case Queue */}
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
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                    <span style={{ fontSize: '13px', fontWeight: 700, color: 'var(--primary-blue)' }}>{c.case_id}</span>
                    <span className={`badge ${c.status === 'RESOLVED' ? 'badge-resolved' : 'badge-escalated'}`}>{c.status}</span>
                  </div>
                  <div style={{ fontSize: '13px', fontWeight: 600, marginBottom: '2px' }}>👤 {c.username} — {c.intent}</div>
                  <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{c.summary}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '4px' }}>{c.created_at}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Transcript Viewer */}
        {selectedCase && (
          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
              <div>
                <h3 style={{ fontSize: '16px', fontWeight: 700 }}>Transcript — {selectedCase.case_id}</h3>
                <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Customer: {selectedCase.username}</p>
              </div>

              {selectedCase.status !== 'RESOLVED' && activeCaseOrderId && (
                <div style={{ display: 'flex', gap: '8px' }}>
                  <button
                    onClick={() => handleDirectAction('APPROVE', activeCaseOrderId)}
                    style={{ padding: '6px 14px', borderRadius: 'var(--radius-pill)', background: '#10b981', color: 'white', fontSize: '12px', fontWeight: 600 }}
                  >
                    ✅ Approve Refund
                  </button>
                  <button
                    onClick={() => handleDirectAction('REJECT', activeCaseOrderId)}
                    style={{ padding: '6px 14px', borderRadius: 'var(--radius-pill)', background: '#ef4444', color: 'white', fontSize: '12px', fontWeight: 600 }}
                  >
                    ❌ Reject Refund
                  </button>
                </div>
              )}
            </div>

            <div style={{ maxHeight: '300px', overflowY: 'auto', background: '#f8fafc', padding: '16px', borderRadius: 'var(--radius-md)', display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {history.length === 0 ? (
                <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>No messages in transcript.</p>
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

      {/* ── Right Column: Co-Pilot ── */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', height: 'fit-content', position: 'sticky', top: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
          <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: '#e0e7ff', color: 'var(--primary-blue)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Shield size={20} />
          </div>
          <div>
            <h3 style={{ fontSize: '16px', fontWeight: 700 }}>Staff AI Co-Pilot</h3>
            <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Natural Language Command Assistant</p>
          </div>
        </div>

        {/* Active Case Context Banner */}
        {selectedCase ? (
          <div style={{ padding: '10px 14px', background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: 'var(--radius-md)', fontSize: '12px', color: '#1e40af', marginBottom: '14px' }}>
            <div style={{ fontWeight: 700, marginBottom: '2px' }}>📌 Active Case: {selectedCase.case_id}</div>
            <div>Customer: <strong>{selectedCase.username}</strong>{activeCaseOrderId ? ` | Order: #${activeCaseOrderId}` : ''}</div>
            <div style={{ marginTop: '2px', color: '#3b82f6' }}>All instructions below will automatically apply to this case.</div>
          </div>
        ) : (
          <div style={{ padding: '10px 14px', background: '#f8fafc', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', fontSize: '12px', color: 'var(--text-muted)', marginBottom: '14px' }}>
            <Info size={13} style={{ display: 'inline', marginRight: '4px' }} />
            Select a case from the left to get started.
          </div>
        )}

        {/* Co-Pilot Response */}
        {copilotReply && (
          <div style={{ padding: '12px 16px', background: '#f0fdf4', border: '1px solid #86efac', borderRadius: 'var(--radius-md)', fontSize: '13px', color: '#166534', marginBottom: '14px', whiteSpace: 'pre-wrap' }}>
            <strong>Co-Pilot:</strong><br />{copilotReply}
          </div>
        )}

        {/* Input */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <textarea
            rows={3}
            value={copilotInput}
            onChange={(e) => setCopilotInput(e.target.value)}
            placeholder={selectedCase ? 'e.g. "Approve the refund — defect confirmed" or "Reply to customer and close case"' : 'Select a case first...'}
            disabled={!selectedCase}
            style={{ width: '100%', padding: '12px', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-subtle)', outline: 'none', fontSize: '13px', background: selectedCase ? '#f8fafc' : '#f1f5f9', resize: 'none' }}
          />
          <button
            onClick={handleCopilotSend}
            disabled={copilotLoading || !selectedCase}
            className="send-btn"
            style={{ width: '100%', justifyContent: 'center' }}
          >
            {copilotLoading ? 'Executing...' : 'Execute Instruction'} <Send size={14} />
          </button>
        </div>

        {/* Suggested Prompts — short, no case IDs */}
        {selectedCase && (
          <div style={{ marginTop: '16px', paddingTop: '14px', borderTop: '1px solid var(--border-subtle)' }}>
            <p style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '8px' }}>Quick Actions:</p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {activeCaseOrderId && (
                <>
                  <button onClick={() => setCopilotInput('Approve the refund — complaint is valid')} className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}>
                    ✅ Approve the refund
                  </button>
                  <button onClick={() => setCopilotInput('Reject the refund — defect was customer caused')} className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}>
                    ❌ Reject the refund
                  </button>
                </>
              )}
              <button onClick={() => setCopilotInput('Resolve this case — issue has been addressed with the customer')} className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}>
                🔒 Resolve case
              </button>
              <button onClick={() => setCopilotInput('Post a message to the customer: We have reviewed your case and will follow up shortly.')} className="filter-pill" style={{ textAlign: 'left', fontSize: '12px' }}>
                💬 Send message to customer
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
