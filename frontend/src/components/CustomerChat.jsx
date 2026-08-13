import React, { useState } from 'react';
import { Send, Bot, User, HeadphoneOff, MessageSquare, AlertCircle } from 'lucide-react';

export default function CustomerChat({ username }) {
  const [messages, setMessages] = useState([
    { sender: 'ai', text: `Hello ${username}! I'm your AI Customer Service Assistant. How can I help you today?` }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [threadId, setThreadId] = useState(() => {
    const key = `thread_id_${username}`;
    const existing = sessionStorage.getItem(key);
    if (existing) return existing;
    const newId = `session-${username}-${Date.now()}`;
    sessionStorage.setItem(key, newId);
    return newId;
  });


  const sendMessage = async (textToSend) => {
    const msg = textToSend || input;
    if (!msg.trim() || loading) return;

    const userMsg = { sender: 'user', text: msg };
    setMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setInput('');
    setLoading(true);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/customer/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: username,
          message: msg,
          thread_id: threadId
        })
      });

      const data = await res.json();
      if (data.thread_id) setThreadId(data.thread_id);

      setMessages((prev) => [...prev, { sender: 'ai', text: data.reply }]);
    } catch (err) {
      setMessages((prev) => [...prev, { sender: 'ai', text: 'Error connecting to Customer Service Agent.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-wrapper">
      <div className="chat-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{
            width: '36px', height: '36px', borderRadius: '50%',
            backgroundColor: 'var(--primary-blue-light)', color: 'var(--primary-blue)',
            display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}>
            <Bot size={20} />
          </div>
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: 600 }}>Customer Service AI Assistant</h3>
            <p style={{ fontSize: '12px', color: 'var(--accent-green)', fontWeight: 500 }}>● Online & Ready</p>
          </div>
        </div>

        <button
          onClick={() => sendMessage('I want to escalate this issue to human support')}
          style={{
            padding: '6px 14px', borderRadius: 'var(--radius-pill)',
            border: '1px solid #fed7aa', backgroundColor: '#fff7ed',
            color: '#c2410c', fontSize: '12px', fontWeight: 600,
            display: 'flex', alignItems: 'center', gap: '6px'
          }}
        >
          <AlertCircle size={14} /> Request Human Support
        </button>
      </div>

      <div className="chat-messages">
        {messages.map((m, i) => (
          <div key={i} className={`message-bubble ${m.sender}`}>
            {m.text}
          </div>
        ))}
        {loading && (
          <div className="message-bubble ai" style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)' }}>
            <span>AI is typing...</span>
          </div>
        )}
      </div>



      <div className="chat-input-area">
        <input
          type="text"
          className="chat-input-field"
          placeholder="Ask about your orders, request cancellations or refunds..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button className="send-btn" onClick={() => sendMessage()} disabled={loading}>
          Send <Send size={14} />
        </button>
      </div>
    </div>
  );
}
