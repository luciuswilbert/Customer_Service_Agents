import React, { useState } from 'react';
import { Home, MessageSquare, Shield, LogOut, Ticket } from 'lucide-react';

import LoginModal from './components/LoginModal';
import CustomerChat from './components/CustomerChat';
import CustomerOrders from './components/CustomerOrders';
import CustomerCases from './components/CustomerCases';
import StaffDashboard from './components/StaffDashboard';

export default function App() {
  const [user, setUser] = useState(null); // { username, role }
  const [activeTab, setActiveTab] = useState('orders'); // 'orders', 'chat', 'staff'

  const handleLoginSuccess = (userData) => {
    setUser(userData);
    if (userData.role === 'staff') {
      setActiveTab('staff');
    } else {
      setActiveTab('orders');
    }
  };

  const handleLogout = () => {
    setUser(null);
  };

  if (!user) {
    return <LoginModal onLoginSuccess={handleLoginSuccess} />;
  }

  const isStaff = user.role.toLowerCase() === 'staff';

  return (
    <div className="app-container">
      {/* Sidebar Navigation (VestraS Style) */}
      <aside className="sidebar">
        <div className="brand-header">
          <div className="brand-icon">V</div>
          <span className="brand-name">VestraS</span>
        </div>

        <ul className="nav-list">
          {!isStaff && (
            <>
              <li>
                <button
                  className={`nav-item ${activeTab === 'orders' ? 'active' : ''}`}
                  onClick={() => setActiveTab('orders')}
                >
                  <Home size={18} /> My Orders
                </button>
              </li>
              <li>
                <button
                  className={`nav-item ${activeTab === 'chat' ? 'active' : ''}`}
                  onClick={() => setActiveTab('chat')}
                >
                  <MessageSquare size={18} /> AI Support Chat
                </button>
              </li>
              <li>
                <button
                  className={`nav-item ${activeTab === 'cases' ? 'active' : ''}`}
                  onClick={() => setActiveTab('cases')}
                >
                  <Ticket size={18} /> My Cases
                </button>
              </li>
            </>
          )}

          {isStaff && (
            <li>
              <button
                className={`nav-item ${activeTab === 'staff' ? 'active' : ''}`}
                onClick={() => setActiveTab('staff')}
              >
                <Shield size={18} /> Staff CS Dashboard
              </button>
            </li>
          )}
        </ul>

        <div style={{ marginTop: 'auto' }}>
          <div className="sidebar-divider" />
          <button className="nav-item" onClick={handleLogout} style={{ color: '#ef4444' }}>
            <LogOut size={18} /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Workspace Area */}
      <main className="main-area">
        {/* Top Header Bar */}
        <header className="top-header" style={{ justifyContent: 'flex-end' }}>
          <div className="user-profile-pill">
            <div className="user-avatar">{user.username.charAt(0).toUpperCase()}</div>
            <div className="user-info">
              <span className="user-name">{user.username}</span>
              <span className="user-role-badge">{user.role}</span>
            </div>
          </div>
        </header>


        {/* Dynamic Page Content */}
        <div className="page-content">
          {activeTab === 'orders' && <CustomerOrders username={user.username} />}
          {activeTab === 'chat' && <CustomerChat username={user.username} />}
          {activeTab === 'cases' && <CustomerCases username={user.username} />}
          {activeTab === 'staff' && <StaffDashboard staffUsername={user.username} />}
        </div>
      </main>
    </div>
  );
}
