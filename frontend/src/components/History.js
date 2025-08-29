import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { historyService } from '../services/historyService';
import './History.css';

const History = () => {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState('login');
  const [isLoading, setIsLoading] = useState(false);
  const [loginHistory, setLoginHistory] = useState([]);
  const [dashboardHistory, setDashboardHistory] = useState([]);
  const [error, setError] = useState(null);

  // Fetch data when component mounts or tab changes
  useEffect(() => {
    const fetchData = async () => {
      setIsLoading(true);
      setError(null);
      
      try {
        if (activeTab === 'login') {
          const response = await historyService.getLoginHistory();
          if (response.success) {
            setLoginHistory(response.data.login_history);
          }
        } else if (activeTab === 'dashboard') {
          const response = await historyService.getDashboardHistory();
          if (response.success) {
            setDashboardHistory(response.data.dashboard_history);
          }
        }
      } catch (error) {
        console.error('Failed to fetch history:', error);
        setError(error.message);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, [activeTab]);

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getStatusBadgeClass = (status) => {
    switch (status.toLowerCase()) {
      case 'success':
        return 'status-success';
      case 'failed':
        return 'status-failed';
      case 'completed':
        return 'status-completed';
      default:
        return 'status-pending';
    }
  };

  const getResultBadgeClass = (result) => {
    switch (result.toLowerCase()) {
      case 'defective':
        return 'result-defective';
      case 'non-defective':
        return 'result-non-defective';
      default:
        return 'result-unknown';
    }
  };

  return (
    <div className="history">
      <div className="history-header">
        <h1>Activity History</h1>
        <p>Track your login sessions and defect detection activities</p>
      </div>

      <div className="history-content">
        {/* Tab Navigation */}
        <div className="history-tabs">
          <button
            className={`history-tab ${activeTab === 'login' ? 'active' : ''}`}
            onClick={() => setActiveTab('login')}
          >
            <span className="tab-icon">🔐</span>
            Login History
          </button>
          <button
            className={`history-tab ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <span className="tab-icon">📊</span>
            Dashboard History
          </button>
        </div>

        {/* Tab Content */}
        <div className="tab-content">
          {isLoading && (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>Loading history data...</p>
            </div>
          )}
          
          {error && (
            <div className="error-state">
              <p>Error: {error}</p>
              <button onClick={() => window.location.reload()} className="retry-button">
                Retry
              </button>
            </div>
          )}
          
          {!isLoading && !error && activeTab === 'login' && (
            <div className="login-history">
              <div className="history-card">
                <div className="history-card-header">
                  <h2>Login Sessions</h2>
                  <div className="history-stats">
                    <span className="stat-item">
                      <span className="stat-label">Total Logins:</span>
                      <span className="stat-value">{loginHistory.length}</span>
                    </span>
                    <span className="stat-item">
                      <span className="stat-label">Successful:</span>
                      <span className="stat-value success">
                        {loginHistory.filter(item => item.status === 'Success').length}
                      </span>
                    </span>
                    <span className="stat-item">
                      <span className="stat-label">Failed:</span>
                      <span className="stat-value failed">
                        {loginHistory.filter(item => item.status === 'Failed').length}
                      </span>
                    </span>
                  </div>
                </div>

                <div className="history-table-container">
                  <table className="history-table">
                    <thead>
                      <tr>
                        <th>Date & Time</th>
                        <th>IP Address</th>
                        <th>Device & Browser</th>
                        <th>Location</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {loginHistory.map((item) => (
                        <tr key={item.id}>
                          <td>
                            <div className="datetime-cell">
                              <span className="date">{formatDate(item.date)}</span>
                              <span className="time">{item.time}</span>
                            </div>
                          </td>
                          <td>
                            <span className="ip-address">{item.ip_address}</span>
                          </td>
                          <td>
                            <div className="device-info">
                              <span className="device-type">{item.device_type}</span>
                              <span className="browser">{item.browser}</span>
                            </div>
                          </td>
                          <td>
                            <span className="location">{item.location}</span>
                          </td>
                          <td>
                            <span className={`status-badge ${getStatusBadgeClass(item.status)}`}>
                              {item.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {!isLoading && !error && activeTab === 'dashboard' && (
            <div className="dashboard-history">
              <div className="history-card">
                <div className="history-card-header">
                  <h2>Defect Detection Activities</h2>
                  <div className="history-stats">
                    <span className="stat-item">
                      <span className="stat-label">Total Analyses:</span>
                      <span className="stat-value">{dashboardHistory.length}</span>
                    </span>
                    <span className="stat-item">
                      <span className="stat-label">Defective:</span>
                      <span className="stat-value defective">
                        {dashboardHistory.filter(item => item.result === 'Defective').length}
                      </span>
                    </span>
                    <span className="stat-item">
                      <span className="stat-label">Non-Defective:</span>
                      <span className="stat-value non-defective">
                        {dashboardHistory.filter(item => item.result === 'Non-Defective').length}
                      </span>
                    </span>
                  </div>
                </div>

                <div className="history-table-container">
                  <table className="history-table">
                    <thead>
                      <tr>
                        <th>Date & Time</th>
                        <th>Image Name</th>
                        <th>Result</th>
                        <th>Confidence</th>
                        <th>Processing Time</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {dashboardHistory.map((item) => (
                        <tr key={item.id}>
                          <td>
                            <div className="datetime-cell">
                              <span className="date">{formatDate(item.date)}</span>
                              <span className="time">{item.time}</span>
                            </div>
                          </td>
                          <td>
                            <span className="image-name">{item.image_name}</span>
                          </td>
                          <td>
                            <span className={`result-badge ${getResultBadgeClass(item.result)}`}>
                              {item.result}
                            </span>
                          </td>
                          <td>
                            <div className="confidence-cell">
                              <span className="confidence-value">{item.confidence}%</span>
                              <div className="confidence-bar">
                                <div 
                                  className="confidence-fill" 
                                  style={{ width: `${item.confidence}%` }}
                                ></div>
                              </div>
                            </div>
                          </td>
                          <td>
                            <span className="processing-time">{item.processing_time}</span>
                          </td>
                          <td>
                            <span className={`status-badge ${getStatusBadgeClass(item.status)}`}>
                              {item.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default History; 