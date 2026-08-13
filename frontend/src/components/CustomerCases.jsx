import React, { useEffect, useState } from 'react';
import { RefreshCw, MessageSquare, ChevronDown, ChevronUp, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function CustomerCases({ username }) {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedCase, setExpandedCase] = useState(null);

  const fetchCases = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/customer/cases/${username}`);
      const data = await res.json();
      setCases(data.cases || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchCases(); }, [username]);

  const toggleCase = (caseId) => {
    setExpandedCase(expandedCase === caseId ? null : caseId);
  };

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
        <h2 className="section-title" style={{ margin: 0 }}>My Support Cases</h2>
        <button onClick={fetchCases} className="filter-pill" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading cases...</p>
      ) : cases.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <MessageSquare size={48} color="var(--text-muted)" style={{ margin: '0 auto 12px auto' }} />
          <p style={{ color: 'var(--text-muted)' }}>No support cases found. Chat with our AI assistant if you need help!</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {cases.map((c) => {
            const isExpanded = expandedCase === c.case_id;
            const isResolved = c.status === 'RESOLVED';
            const hasStaffReply = c.messages?.some(m => m.sender === 'staff');

            return (
              <div key={c.case_id} className="card" style={{ padding: 0, overflow: 'hidden' }}>
                {/* Case Header */}
                <div
                  onClick={() => toggleCase(c.case_id)}
                  style={{ padding: '16px 20px', cursor: 'pointer', display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '12px' }}
                >
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
                      <span style={{ fontSize: '13px', fontWeight: 700, color: 'var(--primary-blue)' }}>{c.case_id}</span>
                      <span className={`badge ${isResolved ? 'badge-cancelled' : 'badge-escalated'}`} style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        {isResolved ? <CheckCircle2 size={10} /> : <AlertCircle size={10} />}
                        {c.status}
                      </span>
                      {hasStaffReply && !isResolved && (
                        <span style={{ fontSize: '11px', background: '#fef9c3', color: '#854d0e', padding: '2px 8px', borderRadius: '20px', fontWeight: 600 }}>
                          🔔 Staff replied
                        </span>
                      )}
                    </div>
                    <div style={{ fontSize: '13px', fontWeight: 600, marginBottom: '2px' }}>{c.intent}</div>
                    <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{c.summary}</div>
                    <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '4px' }}>Opened: {c.created_at}</div>
                  </div>
                  <div style={{ color: 'var(--text-muted)', marginTop: '2px' }}>
                    {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                  </div>
                </div>

                {/* Expandable Thread */}
                {isExpanded && (
                  <div style={{ borderTop: '1px solid var(--border-subtle)', background: '#f8fafc', padding: '16px 20px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                    {c.messages?.length === 0 ? (
                      <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>No messages in this case yet.</p>
                    ) : (
                      c.messages.map((m, i) => {
                        const isStaff = m.sender === 'staff';
                        return (
                          <div key={i} style={{
                            padding: '10px 14px', borderRadius: '8px',
                            background: isStaff ? '#eff6ff' : '#ffffff',
                            border: `1px solid ${isStaff ? '#bfdbfe' : '#e2e8f0'}`,
                            alignSelf: isStaff ? 'flex-start' : 'flex-end',
                            maxWidth: '85%'
                          }}>
                            <div style={{ fontSize: '11px', fontWeight: 700, color: isStaff ? 'var(--primary-blue)' : 'var(--text-muted)', marginBottom: '4px' }}>
                              {isStaff ? '🛡️ Support Staff' : '👤 You'} · {m.timestamp}
                            </div>
                            <div style={{ fontSize: '13px' }}>{m.content}</div>
                          </div>
                        );
                      })
                    )}
                    {isResolved && (
                      <div style={{ fontSize: '12px', textAlign: 'center', color: '#16a34a', fontWeight: 600, marginTop: '4px' }}>
                        ✅ This case has been resolved{c.resolved_at ? ` on ${c.resolved_at}` : ''}.
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
