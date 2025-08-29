import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Mock mode for testing - set to true when backend is not available
const MOCK_MODE = false; // Backend is now running with real authentication

// Enable console logging for debugging
const DEBUG_MODE = true;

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

// Mock user data for testing
const mockUsers = [
  {
    id: 1,
    first_name: 'Ashisha',
    last_name: 'Sharma',
    email: 'ashisha2601@gmail.com',
    company_name: 'INT1',
    industry_name: 'Manufacturing',
    password: 'Ashisha123@' // Match the password you're using
  }
];

// Mock login history for demonstration
const mockLoginHistory = [];

// Mock authentication functions
const mockAuth = {
  async register(userData) {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Check if user already exists
    const existingUser = mockUsers.find(user => user.email === userData.email);
    if (existingUser) {
      throw new Error('User with this email already exists');
    }
    
    // Create new user
    const newUser = {
      id: mockUsers.length + 1,
      ...userData,
      first_name: userData.first_name,
      last_name: userData.last_name,
      company_name: userData.company_name,
      industry_name: userData.industry_name
    };
    
    mockUsers.push(newUser);
    
    // Generate mock token
    const token = `mock_token_${Date.now()}`;
    
    return {
      user: newUser,
      token: token
    };
  },

  async login(email, password) {
    if (DEBUG_MODE) {
      console.log('Mock login attempt:', { email, password });
    }
    
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Find user
    const user = mockUsers.find(u => u.email === email && u.password === password);
    
    if (DEBUG_MODE) {
      console.log('Mock user found:', user);
    }
    
    if (!user) {
      throw new Error('Invalid email or password');
    }
    
    // Generate mock token
    const token = `mock_token_${Date.now()}`;
    
    if (DEBUG_MODE) {
      console.log('Mock login successful, token:', token);
    }
    
    // Log successful login attempt
    this.logLoginAttempt(email, true);
    
    return {
      user: user,
      token: token
    };
  },

  // Log login attempt
  logLoginAttempt(email, success, ipAddress = '192.168.1.100', deviceType = 'Chrome 120.0.0.0', browser = 'Chrome') {
    const loginRecord = {
      id: mockLoginHistory.length + 1,
      email,
      date: new Date().toISOString().split('T')[0],
      time: new Date().toTimeString().split(' ')[0],
      ip_address: ipAddress,
      device_type: deviceType,
      browser,
      location: 'New York, NY',
      status: success ? 'Success' : 'Failed'
    };
    
    mockLoginHistory.push(loginRecord);
    
    if (DEBUG_MODE) {
      console.log('Mock login attempt logged:', loginRecord);
    }
  },

  async getCurrentUser() {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 500));
    
    const token = localStorage.getItem('authToken');
    if (!token || !token.startsWith('mock_token_')) {
      throw new Error('Invalid token');
    }
    
    // Return the first user for demo purposes
    return mockUsers[0];
  },

  async updateProfile(userData) {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Update user data
    const user = mockUsers[0];
    Object.assign(user, userData);
    
    return user;
  },

  // Get mock login history
  getLoginHistory() {
    return mockLoginHistory;
  }
};

export const authService = {
  // User registration
  async register(userData) {
    if (MOCK_MODE) {
      return mockAuth.register(userData);
    }
    
    try {
      const response = await api.post('/api/auth/register', userData);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Registration failed. Please try again.'
      );
    }
  },

  // User login
  async login(email, password) {
    if (MOCK_MODE) {
      return mockAuth.login(email, password);
    }
    
    try {
      const response = await api.post('/api/auth/login', { email, password });
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Login failed. Please check your credentials.'
      );
    }
  },

  // Get current user information
  async getCurrentUser() {
    if (MOCK_MODE) {
      return mockAuth.getCurrentUser();
    }
    
    try {
      const response = await api.get('/api/auth/me');
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get user information.'
      );
    }
  },

  // Update user profile
  async updateProfile(userData) {
    if (MOCK_MODE) {
      return mockAuth.updateProfile(userData);
    }
    
    try {
      const response = await api.put('/api/auth/profile', userData);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to update profile.'
      );
    }
  },

  // Change password
  async changePassword(currentPassword, newPassword) {
    try {
      const response = await api.put('/api/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to change password.'
      );
    }
  },

  // Forgot password
  async forgotPassword(email) {
    try {
      const response = await api.post('/api/auth/forgot-password', { email });
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to send reset email.'
      );
    }
  },

  // Reset password
  async resetPassword(token, newPassword) {
    try {
      const response = await api.post('/auth/reset-password', {
        token,
        new_password: newPassword,
      });
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to reset password.'
      );
    }
  },

  // Get login history (for mock mode)
  getLoginHistory() {
    if (MOCK_MODE) {
      return mockAuth.getLoginHistory();
    }
    return [];
  },
}; 