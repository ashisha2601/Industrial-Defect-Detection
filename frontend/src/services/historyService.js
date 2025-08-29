import axios from 'axios';
import { authService } from './authService';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const MOCK_MODE = false; // Backend history endpoints are now implemented

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle response errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Mock data for when backend is not available
const getMockLoginHistory = () => {
  const mockHistory = [
    {
      id: 1,
      date: '2024-01-15',
      time: '14:30:25',
      ip_address: '192.168.1.100',
      device_type: 'Chrome 120.0.0.0',
      browser: 'Chrome',
      location: 'New York, NY',
      status: 'Success'
    },
    {
      id: 2,
      date: '2024-01-14',
      time: '09:15:42',
      ip_address: '192.168.1.100',
      device_type: 'Safari 17.2',
      browser: 'Safari',
      location: 'New York, NY',
      status: 'Success'
    },
    {
      id: 3,
      date: '2024-01-13',
      time: '16:45:18',
      ip_address: '203.45.67.89',
      device_type: 'Firefox 121.0',
      browser: 'Firefox',
      location: 'Remote Access',
      status: 'Success'
    }
  ];

  // Add current login from authService if available
  const currentLoginHistory = authService.getLoginHistory();
  if (currentLoginHistory.length > 0) {
    mockHistory.unshift(...currentLoginHistory);
  }

  return mockHistory;
};

const getMockDashboardHistory = () => {
  return [
    {
      id: 1,
      date: '2024-01-15',
      time: '15:45:12',
      image_name: 'product_001.jpg',
      result: 'Defective',
      confidence: 87.5,
      processing_time: '2.3s',
      status: 'Completed'
    },
    {
      id: 2,
      date: '2024-01-15',
      time: '14:20:08',
      image_name: 'product_002.jpg',
      result: 'Non-Defective',
      confidence: 94.2,
      processing_time: '1.8s',
      status: 'Completed'
    },
    {
      id: 3,
      date: '2024-01-14',
      time: '16:30:45',
      image_name: 'product_003.jpg',
      result: 'Defective',
      confidence: 76.8,
      processing_time: '3.1s',
      status: 'Completed'
    }
  ];
};

export const historyService = {
  // Get login history
  async getLoginHistory(limit = 50, offset = 0) {
    if (MOCK_MODE) {
      // Return mock data
      const mockData = getMockLoginHistory();
      const paginatedData = mockData.slice(offset, offset + limit);
      
      return {
        success: true,
        message: 'Login history retrieved successfully',
        data: {
          login_history: paginatedData,
          total_count: mockData.length,
          limit: limit,
          offset: offset
        }
      };
    }

    try {
      const response = await api.get(`/api/history/login-history?limit=${limit}&offset=${offset}`);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get login history.'
      );
    }
  },

  // Get dashboard history (using defects API)
  async getDashboardHistory(limit = 50, offset = 0) {
    if (MOCK_MODE) {
      // Return mock data
      const mockData = getMockDashboardHistory();
      const paginatedData = mockData.slice(offset, offset + limit);
      
      return {
        success: true,
        message: 'Dashboard history retrieved successfully',
        data: {
          dashboard_history: paginatedData,
          total_count: mockData.length,
          limit: limit,
          offset: offset
        }
      };
    }

    try {
      // Use the actual history endpoint to get dashboard history
      const response = await api.get(`/api/history/dashboard-history?limit=${limit}&offset=${offset}`);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get dashboard history.'
      );
    }
  },

  // Log login attempt
  async logLoginAttempt(loginData) {
    if (MOCK_MODE) {
      // In mock mode, just return success
      return {
        success: true,
        message: 'Login attempt logged successfully',
        data: {}
      };
    }

    try {
      const response = await api.post('/api/history/log-login', loginData);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to log login attempt.'
      );
    }
  },

  // Log dashboard activity
  async logDashboardActivity(activityData) {
    if (MOCK_MODE) {
      // In mock mode, just return success
      return {
        success: true,
        message: 'Dashboard activity logged successfully',
        data: {}
      };
    }

    try {
      const response = await api.post('/api/history/log-dashboard-activity', activityData);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to log dashboard activity.'
      );
    }
  },
}; 