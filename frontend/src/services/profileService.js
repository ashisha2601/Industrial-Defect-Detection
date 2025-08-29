import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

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

export const profileService = {
  // Get user profile
  async getProfile() {
    try {
      const response = await api.get('/api/customers/profile');
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get profile.'
      );
    }
  },

  // Update user profile
  async updateProfile(profileData) {
    try {
      // Send the data directly as the backend now expects frontend field names
      const updateData = {
        firstName: profileData.firstName,
        lastName: profileData.lastName,
        companyName: profileData.companyName,
        industryName: profileData.industryName,
        designation: profileData.designation,
        gender: profileData.gender
      };

      const response = await api.put('/api/customers/profile', updateData);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to update profile.'
      );
    }
  }
};

export default profileService;
