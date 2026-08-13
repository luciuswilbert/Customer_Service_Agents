import React, { useEffect, useState } from 'react';
import { Package, Clock, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';

export default function CustomerOrders({ username }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchOrders = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/customer/orders/${username}`);
      const data = await res.json();
      setOrders(data.orders || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, [username]);

  const getStatusBadge = (status) => {
    switch (status.toLowerCase()) {
      case 'packaged': return <span className="badge badge-packaged"><Clock size={12} /> Packaged</span>;
      case 'shipped': return <span className="badge badge-shipped"><Package size={12} /> Shipped</span>;
      case 'cancelled': return <span className="badge badge-cancelled"><XCircle size={12} /> Cancelled</span>;
      case 'refund': return <span className="badge badge-refund"><RefreshCw size={12} /> Refund Pending</span>;
      default: return <span className="badge badge-shipped">{status}</span>;
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
        <h2 className="section-title" style={{ margin: 0 }}>My Orders</h2>
        <button onClick={fetchOrders} className="filter-pill" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <RefreshCw size={14} /> Refresh
        </button>
      </div>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading orders...</p>
      ) : orders.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
          <Package size={48} color="var(--text-muted)" style={{ margin: '0 auto 12px auto' }} />
          <p style={{ color: 'var(--text-muted)' }}>No orders found for user '{username}'</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
          {orders.map((o) => (
            <div key={o.order_id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>ORDER #{o.order_id}</span>
                {getStatusBadge(o.status)}
              </div>

              <div style={{ padding: '16px', background: '#f8fafc', borderRadius: 'var(--radius-md)', display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: '#e0e7ff', color: 'var(--primary-blue)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Package size={20} />
                </div>
                <div>
                  <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                    Arrival: {o.expected_arrival.trim().split(/\s+/)[0].replace('_', ' ')}
                  </div>

                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
