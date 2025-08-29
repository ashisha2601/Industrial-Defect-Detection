import React from 'react';
import './AnalysisResults.css';

const AnalysisResults = ({ results, originalImage, onNewAnalysis }) => {
  if (!results) {
    return null;
  }

  const {
    classification,
    defectPercentage,
    defectMaskImage,
    operationalImpact,
    priority,
    operationalDetails,
    processingTime,
    category,
    confidence
  } = results;

  const getPriorityColor = (priority) => {
    const colors = {
      'Critical': '#dc2626',
      'High': '#ea580c',
      'Medium': '#d97706',
      'Low': '#65a30d',
      'Minimal': '#059669'
    };
    return colors[priority] || '#6b7280';
  };

  const getClassificationColor = (classification) => {
    return classification === 'Defective' ? '#dc2626' : '#059669';
  };

  return (
    <div className="analysis-results">
      <div className="results-header">
        <h2>🔍 Analysis Results</h2>
        <div className="processing-info">
          <span>Category: <strong>{category}</strong></span>
          <span>Processing Time: <strong>{processingTime}s</strong></span>
        </div>
      </div>

      {/* Image Comparison */}
      <div className="image-comparison">
        <div className="image-container">
          <h3>Original Image</h3>
          <img src={originalImage} alt="Original" className="result-image" />
        </div>
        
        {defectMaskImage && (
          <div className="image-container">
            <h3>Defect Mask</h3>
            <img src={defectMaskImage} alt="Defect Mask" className="result-image mask-image" />
            <p className="mask-description">
              White areas indicate detected defects
            </p>
          </div>
        )}
      </div>

      {/* Classification Results */}
      <div className="result-card classification-card">
        <h3>🎯 Classification Results</h3>
        <div className="classification-content">
          <div className="classification-main">
            <div 
              className="status-badge" 
              style={{ backgroundColor: getClassificationColor(classification) }}
            >
              {classification}
            </div>
            <div className="confidence-section">
              <div className="confidence-label">
                Model Confidence: {confidence}%
              </div>
              <div className="confidence-bar">
                <div 
                  className="confidence-fill"
                  style={{ width: `${confidence}%` }}
                ></div>
              </div>
            </div>
          </div>
          
          {defectPercentage > 0 && (
            <div className="defect-percentage">
              <h4>Defect Coverage</h4>
              <div className="percentage-display">
                <span className="percentage-number">{defectPercentage}%</span>
                <span className="percentage-label">of image area</span>
              </div>
              <div className="percentage-bar">
                <div 
                  className="percentage-fill"
                  style={{ width: `${Math.min(defectPercentage, 100)}%` }}
                ></div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Operational Impact */}
      <div className="result-card impact-card">
        <h3>⚡ Operational Impact Prediction</h3>
        <div className="impact-content">
          <div className="impact-summary">
            <div className="impact-percentage">
              <span className="impact-number">{operationalImpact}%</span>
              <span className="impact-label">Risk Level</span>
            </div>
            <div 
              className="priority-badge"
              style={{ backgroundColor: getPriorityColor(priority) }}
            >
              {priority} Priority
            </div>
          </div>
          
          <div className="impact-details">
            <div className="impact-item">
              <div className="impact-icon">⏱️</div>
              <div className="impact-info">
                <span className="impact-title">Estimated Downtime</span>
                <span className="impact-value">{operationalDetails.estimatedDowntime}</span>
              </div>
            </div>
            
            <div className="impact-item">
              <div className="impact-icon">💰</div>
              <div className="impact-info">
                <span className="impact-title">Cost Impact</span>
                <span className="impact-value">{operationalDetails.costImpact}</span>
              </div>
            </div>
            
            <div className="impact-item">
              <div className="impact-icon">⚠️</div>
              <div className="impact-info">
                <span className="impact-title">Risk Level</span>
                <span className="impact-value">{operationalDetails.riskLevel}</span>
              </div>
            </div>
          </div>

          <div className="impact-bar-container">
            <div className="impact-bar">
              <div 
                className="impact-bar-fill"
                style={{ 
                  width: `${operationalImpact}%`,
                  backgroundColor: getPriorityColor(priority)
                }}
              ></div>
            </div>
            <div className="impact-scale">
              <span>0%</span>
              <span>50%</span>
              <span>100%</span>
            </div>
          </div>
        </div>
      </div>

      {/* Recommendations */}
      <div className="result-card recommendations-card">
        <h3>💡 Recommendations</h3>
        <div className="recommendations-content">
          {classification === 'Defective' ? (
            <div className="recommendation-list">
              <div className="recommendation-item urgent">
                <div className="rec-icon">🚨</div>
                <div className="rec-content">
                  <h4>Immediate Action Required</h4>
                  <p>Defect detected with {operationalImpact}% operational impact risk. Remove from production line immediately.</p>
                </div>
              </div>
              
              {priority === 'Critical' || priority === 'High' ? (
                <div className="recommendation-item high">
                  <div className="rec-icon">🔧</div>
                  <div className="rec-content">
                    <h4>Quality Control Review</h4>
                    <p>Investigate root cause and review quality control processes to prevent similar defects.</p>
                  </div>
                </div>
              ) : null}
              
              <div className="recommendation-item info">
                <div className="rec-icon">📊</div>
                <div className="rec-content">
                  <h4>Document and Track</h4>
                  <p>Log this defect for trend analysis and continuous improvement initiatives.</p>
                </div>
              </div>
            </div>
          ) : (
            <div className="recommendation-list">
              <div className="recommendation-item success">
                <div className="rec-icon">✅</div>
                <div className="rec-content">
                  <h4>Quality Approved</h4>
                  <p>No defects detected. Product meets quality standards and can proceed in the production line.</p>
                </div>
              </div>
              
              <div className="recommendation-item info">
                <div className="rec-icon">📈</div>
                <div className="rec-content">
                  <h4>Continue Monitoring</h4>
                  <p>Maintain regular quality inspections to ensure consistent product quality.</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Action Buttons */}
      <div className="results-actions">
        <button onClick={onNewAnalysis} className="btn btn-primary">
          🔄 Analyze New Image
        </button>
        <button 
          onClick={() => window.print()} 
          className="btn btn-secondary"
        >
          🖨️ Print Report
        </button>
        <button 
          onClick={() => {
            const data = {
              classification,
              defectPercentage,
              operationalImpact,
              category,
              timestamp: new Date().toISOString()
            };
            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `defect-analysis-${Date.now()}.json`;
            a.click();
            URL.revokeObjectURL(url);
          }}
          className="btn btn-secondary"
        >
          💾 Export Data
        </button>
      </div>
    </div>
  );
};

export default AnalysisResults;
