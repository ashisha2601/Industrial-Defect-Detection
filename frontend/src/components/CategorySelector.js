import React, { useState, useEffect } from 'react';
import { mlService } from '../services/mlService';
import './CategorySelector.css';

const CategorySelector = ({ selectedCategory, onCategoryChange, disabled = false }) => {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Category display names and descriptions
  const categoryInfo = {
    bottle: { name: 'Bottle', description: 'Glass bottles and containers' },
    cable: { name: 'Cable', description: 'Electrical cables and wires' },
    capsule: { name: 'Capsule', description: 'Pharmaceutical capsules' },
    carpet: { name: 'Carpet', description: 'Textile carpets and rugs' },
    grid: { name: 'Grid', description: 'Metal grids and meshes' },
    hazelnut: { name: 'Hazelnut', description: 'Food products - hazelnuts' },
    leather: { name: 'Leather', description: 'Leather products and materials' },
    metal_nut: { name: 'Metal Nut', description: 'Metal nuts and fasteners' },
    pill: { name: 'Pill', description: 'Pharmaceutical pills and tablets' },
    screw: { name: 'Screw', description: 'Screws and threaded fasteners' },
    tile: { name: 'Tile', description: 'Ceramic and floor tiles' },
    toothbrush: { name: 'Toothbrush', description: 'Personal care toothbrushes' },
    transistor: { name: 'Transistor', description: 'Electronic transistors' },
    wood: { name: 'Wood', description: 'Wood products and lumber' },
    zipper: { name: 'Zipper', description: 'Clothing zippers and fasteners' }
  };

  useEffect(() => {
    loadCategories();
  }, []);

  const loadCategories = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await mlService.getAvailableCategories();
      
      if (response.success && response.data.categories) {
        setCategories(response.data.categories);
      } else {
        throw new Error('Invalid response format');
      }
    } catch (err) {
      setError(err.message || 'Failed to load categories');
      console.error('Error loading categories:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCategorySelect = (category) => {
    if (!disabled && onCategoryChange) {
      onCategoryChange(category);
    }
  };

  if (loading) {
    return (
      <div className="category-selector">
        <h3>Select Object Category</h3>
        <div className="category-loading">
          <div className="loading-spinner"></div>
          <p>Loading available categories...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="category-selector">
        <h3>Select Object Category</h3>
        <div className="category-error">
          <p>❌ {error}</p>
          <button onClick={loadCategories} className="retry-btn">
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="category-selector">
      <h3>Select Object Category</h3>
      <p className="category-description">
        Choose the type of object in your image for accurate defect detection.
      </p>
      
      <div className="categories-grid">
        {categories.map((category) => {
          const info = categoryInfo[category] || { 
            name: category.charAt(0).toUpperCase() + category.slice(1), 
            description: `${category} products`
          };
          
          return (
            <div
              key={category}
              className={`category-card ${selectedCategory === category ? 'selected' : ''} ${disabled ? 'disabled' : ''}`}
              onClick={() => handleCategorySelect(category)}
              role="button"
              tabIndex={disabled ? -1 : 0}
              onKeyPress={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  handleCategorySelect(category);
                }
              }}
            >
              <div className="category-info">
                <h4>{info.name}</h4>
                <p>{info.description}</p>
              </div>
              {selectedCategory === category && (
                <div className="selected-indicator">✓</div>
              )}
            </div>
          );
        })}
      </div>
      
      {categories.length > 0 && (
        <div className="category-stats">
          <p>✅ {categories.length} ML models available</p>
        </div>
      )}
    </div>
  );
};

export default CategorySelector;
