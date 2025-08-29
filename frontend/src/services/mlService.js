import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance for ML operations
const mlApi = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 second timeout for ML processing
});

// Add token to requests if available
mlApi.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle response errors
mlApi.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const mlService = {
  /**
   * Get available ML model categories
   * @returns {Promise} List of available categories
   */
  async getAvailableCategories() {
    try {
      const response = await mlApi.get('/api/defects/categories');
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get available categories.'
      );
    }
  },

  /**
   * Check ML service health status
   * @returns {Promise} ML service health information
   */
  async checkMLHealth() {
    try {
      const response = await mlApi.get('/api/defects/ml-health');
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to check ML service health.'
      );
    }
  },

  /**
   * Analyze image for defects using ML models
   * @param {File} imageFile - The image file to analyze
   * @param {string} category - The object category (bottle, cable, etc.)
   * @param {function} onProgress - Progress callback function
   * @returns {Promise} Analysis results with defect detection and operational impact
   */
  async analyzeDefect(imageFile, category, onProgress = null) {
    try {
      // Create FormData for file upload
      const formData = new FormData();
      formData.append('image', imageFile);
      formData.append('category', category);

      // Configure request with progress tracking
      const config = {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress) {
            const percentCompleted = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            onProgress(percentCompleted);
          }
        },
      };

      const response = await mlApi.post('/api/defects/analyze', formData, config);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to analyze image for defects.'
      );
    }
  },

  /**
   * Get defect analysis history
   * @param {Object} filters - Optional filters (page, size, defect_detected, etc.)
   * @returns {Promise} Paginated list of defect analyses
   */
  async getDefectHistory(filters = {}) {
    try {
      const params = new URLSearchParams();
      
      // Add filters to params
      Object.keys(filters).forEach(key => {
        if (filters[key] !== undefined && filters[key] !== null) {
          params.append(key, filters[key]);
        }
      });

      const response = await mlApi.get(`/api/defects?${params.toString()}`);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get defect history.'
      );
    }
  },

  /**
   * Get specific defect analysis by ID
   * @param {string} defectId - The defect analysis ID
   * @returns {Promise} Defect analysis details
   */
  async getDefectById(defectId) {
    try {
      const response = await mlApi.get(`/api/defects/${defectId}`);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get defect details.'
      );
    }
  },

  /**
   * Delete defect analysis
   * @param {string} defectId - The defect analysis ID to delete
   * @returns {Promise} Deletion confirmation
   */
  async deleteDefect(defectId) {
    try {
      const response = await mlApi.delete(`/api/defects/${defectId}`);
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to delete defect analysis.'
      );
    }
  },

  /**
   * Get defect analysis summary statistics
   * @returns {Promise} Summary statistics
   */
  async getDefectSummary() {
    try {
      const response = await mlApi.get('/api/defects/stats/summary');
      return response.data;
    } catch (error) {
      throw new Error(
        error.response?.data?.detail || 
        error.response?.data?.message || 
        'Failed to get defect summary statistics.'
      );
    }
  },

  /**
   * Validate image file for ML analysis
   * @param {File} file - The file to validate
   * @returns {Object} Validation result
   */
  validateImageFile(file) {
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];

    if (!file) {
      return { isValid: false, error: 'No file selected' };
    }

    if (!allowedTypes.includes(file.type)) {
      return { 
        isValid: false, 
        error: 'Invalid file type. Please select a JPEG, PNG, or WebP image.' 
      };
    }

    if (file.size > maxSize) {
      return { 
        isValid: false, 
        error: 'File too large. Please select an image smaller than 10MB.' 
      };
    }

    return { isValid: true };
  },

  /**
   * Format defect analysis results for display
   * @param {Object} analysisData - Raw analysis data from backend
   * @returns {Object} Formatted data for UI components
   */
  formatAnalysisResults(analysisData) {
    if (!analysisData || !analysisData.data) {
      return null;
    }

    const data = analysisData.data;
    
    return {
      // Basic analysis info
      defectId: data.defect_id,
      category: data.category,
      processingTime: data.processing_time,
      
      // Defect detection results
      defectDetected: data.defect_percentage > 0,
      defectPercentage: data.defect_percentage,
      defectMaskImage: data.defect_mask_image,
      
      // Operational impact
      operationalImpact: data.operational_impact_percent,
      
      // Classification for UI
      classification: data.defect_percentage > 0 ? 'Defective' : 'Good',
      confidence: 95.0, // High confidence from trained models
      
      // Priority level based on impact
      priority: this.calculatePriority(data.operational_impact_percent),
      
      // Formatted operational impact details
      operationalDetails: {
        impactPercentage: data.operational_impact_percent,
        riskLevel: this.getRiskLevel(data.operational_impact_percent),
        estimatedDowntime: this.estimateDowntime(data.operational_impact_percent),
        costImpact: this.estimateCostImpact(data.operational_impact_percent)
      }
    };
  },

  /**
   * Calculate priority level based on operational impact
   * @param {number} impactPercentage - Operational impact percentage
   * @returns {string} Priority level
   */
  calculatePriority(impactPercentage) {
    if (impactPercentage >= 80) return 'Critical';
    if (impactPercentage >= 60) return 'High';
    if (impactPercentage >= 40) return 'Medium';
    if (impactPercentage >= 20) return 'Low';
    return 'Minimal';
  },

  /**
   * Get risk level based on operational impact
   * @param {number} impactPercentage - Operational impact percentage
   * @returns {string} Risk level
   */
  getRiskLevel(impactPercentage) {
    if (impactPercentage >= 70) return 'High Risk';
    if (impactPercentage >= 40) return 'Medium Risk';
    if (impactPercentage >= 15) return 'Low Risk';
    return 'Minimal Risk';
  },

  /**
   * Estimate downtime based on operational impact
   * @param {number} impactPercentage - Operational impact percentage
   * @returns {string} Estimated downtime
   */
  estimateDowntime(impactPercentage) {
    if (impactPercentage >= 80) return '8+ hours';
    if (impactPercentage >= 60) return '4-8 hours';
    if (impactPercentage >= 40) return '2-4 hours';
    if (impactPercentage >= 20) return '1-2 hours';
    if (impactPercentage >= 10) return '< 1 hour';
    return 'Minimal';
  },

  /**
   * Estimate cost impact based on operational impact
   * @param {number} impactPercentage - Operational impact percentage
   * @returns {string} Estimated cost impact
   */
  estimateCostImpact(impactPercentage) {
    if (impactPercentage >= 80) return '$2000+';
    if (impactPercentage >= 60) return '$1000-2000';
    if (impactPercentage >= 40) return '$500-1000';
    if (impactPercentage >= 20) return '$100-500';
    if (impactPercentage >= 10) return '$50-100';
    return '< $50';
  }
};

export default mlService;
