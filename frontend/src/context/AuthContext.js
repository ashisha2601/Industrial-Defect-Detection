import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/authService';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Check if user is already logged in (e.g., from localStorage)
    const checkAuthStatus = async () => {
      try {
        console.log('AuthContext: Checking auth status...');
        const token = localStorage.getItem('authToken');
        console.log('AuthContext: Token found:', token ? 'Yes' : 'No');
        
        if (token) {
          const userData = await authService.getCurrentUser();
          console.log('AuthContext: User data retrieved:', userData);
          setUser(userData);
        }
      } catch (error) {
        console.error('Auth check failed:', error);
        localStorage.removeItem('authToken');
      } finally {
        setLoading(false);
        console.log('AuthContext: Loading set to false');
      }
    };

    checkAuthStatus();
  }, []);

  const login = async (email, password) => {
    try {
      console.log('AuthContext: Login attempt started');
      setError(null);
      const response = await authService.login(email, password);
      console.log('AuthContext: Login response received:', response);
      
      // Handle both old and new response structures
      let user, token;
      
      if (response.user && response.token) {
        // New structure
        user = response.user;
        token = response.token;
      } else if (response.user && response.access_token) {
        // Alternative structure
        user = response.user;
        token = response.access_token;
      } else if (response.access_token) {
        // Old structure - we need to get user data
        token = response.access_token;
        try {
          user = await authService.getCurrentUser();
        } catch (error) {
          console.error('Failed to get user data:', error);
          throw new Error('Login successful but failed to get user information');
        }
      } else {
        throw new Error('Invalid response format from server');
      }
      
      setUser(user);
      localStorage.setItem('authToken', token);
      console.log('AuthContext: User state updated, token stored');
      return { success: true };
    } catch (error) {
      console.error('AuthContext: Login error:', error);
      setError(error.message);
      return { success: false, error: error.message };
    }
  };

  const register = async (userData) => {
    try {
      setError(null);
      const response = await authService.register(userData);
      
      // Check if registration was successful
      if (response.success && response.data) {
        // Registration successful - don't log in automatically
        // User will be redirected to login page
        console.log('Registration successful, user should login manually');
        return { success: true };
      } else {
        throw new Error(response.message || 'Registration failed');
      }
    } catch (error) {
      console.error('AuthContext: Registration error:', error);
      setError(error.message);
      return { success: false, error: error.message };
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('authToken');
    setError(null);
  };

  const clearError = () => {
    setError(null);
  };

  const value = {
    user,
    loading,
    error,
    login,
    register,
    logout,
    clearError,
    isAuthenticated: !!user
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 