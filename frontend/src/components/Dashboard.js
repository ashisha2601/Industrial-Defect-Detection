import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { mlService } from '../services/mlService';
import CategorySelector from './CategorySelector';
import AnalysisResults from './AnalysisResults';
import './Dashboard.css';

const Dashboard = () => {
  const { user } = useAuth();
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const [mlHealth, setMlHealth] = useState(null);
  const [stats, setStats] = useState({
    totalInspections: 0,
    defectsFound: 0,
    qualityScore: 100,
    avgProcessingTime: 0
  });

  // Load ML service health and stats on component mount
  useEffect(() => {
    checkMLHealth();
    loadStats();
  }, []);

  const checkMLHealth = async () => {
    try {
      const health = await mlService.checkMLHealth();
      setMlHealth(health.data);
    } catch (err) {
      console.error('Failed to check ML health:', err);
    }
  };

  const loadStats = async () => {
    try {
      const summary = await mlService.getDefectSummary();
      if (summary.success) {
        setStats({
          totalInspections: summary.data.totalAnalyses || 0,
          defectsFound: summary.data.defectiveCount || 0,
          qualityScore: summary.data.totalAnalyses > 0 
            ? Math.round((1 - (summary.data.defectiveCount / summary.data.totalAnalyses)) * 100)
            : 100,
          avgProcessingTime: 0 // Will be updated with actual processing times
        });
      }
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDragIn = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.dataTransfer.items && e.dataTransfer.items.length > 0) {
      setDragActive(true);
    }
  };

  const handleDragOut = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedImage(file);
      const reader = new FileReader();
      reader.onload = (e) => setImagePreview(e.target.result);
      reader.readAsDataURL(file);
    }
  };

  const handleFileInput = (e) => {
    const file = e.target.files[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedImage || !selectedCategory) {
      setError('Please select both an image and a category before analyzing.');
      return;
    }

    // Validate image file
    const validation = mlService.validateImageFile(selectedImage);
    if (!validation.isValid) {
      setError(validation.error);
      return;
    }

    setIsAnalyzing(true);
    setError(null);
    setUploadProgress(0);
    
    try {
      // Call ML service for analysis
      const response = await mlService.analyzeDefect(
        selectedImage, 
        selectedCategory,
        (progress) => setUploadProgress(progress)
      );

      if (response.success) {
        // Format results for display
        const formattedResults = mlService.formatAnalysisResults(response);
        setAnalysisResults(formattedResults);
        
        // Update stats
        loadStats();
        
        // Update average processing time
        setStats(prev => ({
          ...prev,
          avgProcessingTime: response.data.processing_time || prev.avgProcessingTime
        }));
      } else {
        throw new Error(response.message || 'Analysis failed');
      }
    } catch (err) {
      setError(err.message || 'Failed to analyze image. Please try again.');
      console.error('Analysis error:', err);
    } finally {
      setIsAnalyzing(false);
      setUploadProgress(0);
    }
  };

  const handleClear = () => {
    setSelectedImage(null);
    setImagePreview(null);
    setSelectedCategory('');
    setAnalysisResults(null);
    setError(null);
    setUploadProgress(0);
  };

  const handleNewAnalysis = () => {
    handleClear();
  };

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>AI Powered Detection System</h1>
        <p>Upload an image and select the object category to analyze for defects using our ML models</p>
        
        {/* ML Health Status */}
        {mlHealth && (
          <div className="ml-status">
            <span className={`status-indicator ${mlHealth.lstm_model_loaded ? 'online' : 'offline'}`}>
              {mlHealth.lstm_model_loaded ? '🟢 ML Service Online' : '🔴 ML Service Offline'}
            </span>
            <span className="model-count">
              {mlHealth.available_categories} models available
            </span>
          </div>
        )}
      </div>

      <div className="dashboard-content">
        
        {/* Error Display */}
        {error && (
          <div className="error-banner">
            <div className="error-content">
              <span className="error-icon">⚠️</span>
              <span className="error-message">{error}</span>
              <button 
                onClick={() => setError(null)} 
                className="error-close"
                aria-label="Close error"
              >
                ✕
              </button>
            </div>
          </div>
        )}

        {/* Category Selection */}
        {!analysisResults && (
          <CategorySelector
            selectedCategory={selectedCategory}
            onCategoryChange={setSelectedCategory}
            disabled={isAnalyzing}
          />
        )}
        {/* Image Upload Section */}
        {!analysisResults && (
          <div className="upload-section">
            <h2>Image Upload</h2>
            <div 
              className={`upload-zone ${dragActive ? 'drag-active' : ''} ${imagePreview ? 'has-image' : ''} ${isAnalyzing ? 'analyzing' : ''}`}
            onDragEnter={handleDragIn}
            onDragLeave={handleDragOut}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            {!imagePreview ? (
              <>
                <div className="upload-icon">
                  <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M21 19V5C21 3.9 20.1 3 19 3H5C3.9 3 3 3.9 3 5V19C3 20.1 3.9 21 5 21H19C20.1 21 21 20.1 21 19ZM8.5 13.5L11 16.51L14.5 12L19 18H5L8.5 13.5Z" fill="currentColor"/>
                  </svg>
                </div>
                <h3>Drag & Drop Image Here</h3>
                <p>or</p>
                <label htmlFor="file-input" className="btn btn-primary">
                  Browse Files
                </label>
                <input
                  id="file-input"
                  type="file"
                  accept="image/*"
                  onChange={handleFileInput}
                  style={{ display: 'none' }}
                />
                <p className="upload-hint">Supports: JPG, PNG, JPEG (Max: 10MB)</p>
              </>
            ) : (
              <div className="image-preview-container">
                <img src={imagePreview} alt="Preview" className="image-preview" />
                
                {/* Analysis Progress */}
                {isAnalyzing && (
                  <div className="analysis-progress">
                    <div className="progress-bar">
                      <div 
                        className="progress-fill"
                        style={{ width: `${uploadProgress}%` }}
                      ></div>
                    </div>
                    <p className="progress-text">
                      {uploadProgress < 100 ? `Uploading... ${uploadProgress}%` : 'Analyzing with ML models...'}
                    </p>
                  </div>
                )}
                
                <div className="image-actions">
                  <button 
                    onClick={handleAnalyze} 
                    className="btn btn-primary" 
                    disabled={isAnalyzing || !selectedCategory}
                  >
                    {isAnalyzing ? '🔄 Analyzing...' : '🚀 Analyze Defects'}
                  </button>
                  <button 
                    onClick={handleClear} 
                    className="btn btn-secondary"
                    disabled={isAnalyzing}
                  >
                    🗑️ Clear Image
                  </button>
                </div>
                
                {!selectedCategory && !isAnalyzing && (
                  <p className="category-reminder">
                    ⚠️ Please select a category above before analyzing
                  </p>
                )}
              </div>
            )}
          </div>
        </div>
        )}

        {/* Analysis Results Section */}
        {analysisResults && (
          <AnalysisResults 
            results={analysisResults}
            originalImage={imagePreview}
            onNewAnalysis={handleNewAnalysis}
          />
        )}

        {/* Quick Stats */}
        {!analysisResults && (
          <div className="quick-stats">
            <div className="stat-card">
              <div className="stat-icon">📊</div>
              <h3>Total Inspections</h3>
              <p className="stat-number">{stats.totalInspections}</p>
              <p className="stat-label">
                {stats.totalInspections === 0 ? 'No inspections yet' : 'Completed analyses'}
              </p>
            </div>

            <div className="stat-card">
              <div className="stat-icon">🔍</div>
              <h3>Defects Found</h3>
              <p className="stat-number">{stats.defectsFound}</p>
              <p className="stat-label">
                {stats.defectsFound === 0 ? 'No defects detected' : 'Defective products'}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard; 