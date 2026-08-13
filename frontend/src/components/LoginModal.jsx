import React, { useState } from 'react';
import { User, Shield, Key, ArrowRight } from 'lucide-react';

export default function LoginModal({ onLoginSuccess }) {
  const [username, setUsername] = useState('lucius');
  const [password, setPassword] = useState('123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const res = await fetch('http://127.0.0.1:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      if (!res.ok) {
        throw new Error('Invalid username or password');
      }

      const data = await res.json();
      onLoginSuccess(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const quickSelect = (u, p) => {
    setUsername(u);
    setPassword(p);
  };

  return (
    <div style={{
      position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
      backgroundColor: 'rgba(15, 23, 42, 0.6)', backdropFilter: 'blur(4px)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000
    }}>
      <div className="card" style={{ width: '420px', padding: '32px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
          <div className="brand-icon" style={{ width: '40px', height: '40px', fontSize: '18px' }}>V</div>
          <div>
            <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Welcome to VestraS</h2>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Select a demo account to sign in</p>
          </div>
        </div>

        {error && (
          <div style={{
            padding: '10px 14px', background: '#fee2e2', color: '#b91c1c',
            borderRadius: '8px', fontSize: '13px', marginBottom: '16px'
          }}>
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div>
            <label style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px', display: 'block' }}>Username</label>
            <div style={{ display: 'flex', alignItems: 'center', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-pill)', padding: '8px 16px', background: '#f8fafc' }}>
              <User size={16} color="var(--text-muted)" style={{ marginRight: '8px' }} />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                style={{ border: 'none', background: 'transparent', outline: 'none', width: '100%', fontSize: '14px' }}
                required
              />
            </div>
          </div>

          <div>
            <label style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px', display: 'block' }}>Password</label>
            <div style={{ display: 'flex', alignItems: 'center', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-pill)', padding: '8px 16px', background: '#f8fafc' }}>
              <Key size={16} color="var(--text-muted)" style={{ marginRight: '8px' }} />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                style={{ border: 'none', background: 'transparent', outline: 'none', width: '100%', fontSize: '14px' }}
                required
              />
            </div>
          </div>

          <button
            type="submit"
            className="send-btn"
            disabled={loading}
            style={{ width: '100%', justifyContent: 'center', marginTop: '8px', padding: '12px' }}
          >
            {loading ? 'Signing in...' : 'Sign In'} <ArrowRight size={16} />
          </button>
        </form>

        <div style={{ marginTop: '24px', paddingTop: '16px', borderTop: '1px solid var(--border-subtle)' }}>
          <p style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '8px' }}>Demo Quick Login:</p>
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <button
              onClick={() => quickSelect('lucius', '123')}
              className="filter-pill"
              style={{ fontSize: '12px', padding: '6px 12px' }}
            >
              👤 Customer (lucius)
            </button>
            <button
              onClick={() => quickSelect('jesslyn', '123')}
              className="filter-pill"
              style={{ fontSize: '12px', padding: '6px 12px' }}
            >
              👤 Customer (jesslyn)
            </button>
            <button
              onClick={() => quickSelect('staff', 'staff123')}
              className="filter-pill"
              style={{ fontSize: '12px', padding: '6px 12px', background: '#e0e7ff', color: 'var(--primary-blue)' }}
            >
              🛡️ Staff (staff)
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
