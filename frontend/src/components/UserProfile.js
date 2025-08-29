import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import profileService from '../services/profileService';
import './UserProfile.css';

const UserProfile = () => {
  const { user } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formData, setFormData] = useState({
    firstName: user?.firstName || user?.first_name || '',
    lastName: user?.lastName || user?.last_name || '',
    email: user?.email || '',
    companyName: user?.companyName || user?.company_name || '',
    industryName: user?.industryName || user?.industry_name || '',
    designation: user?.designation || '',
    gender: user?.gender || ''
  });
  const [errors, setErrors] = useState({});

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Clear field-specific error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: null
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.firstName.trim()) {
      newErrors.firstName = 'First name is required';
    }
    if (!formData.lastName.trim()) {
      newErrors.lastName = 'Last name is required';
    }
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address';
    }
    if (!formData.companyName.trim()) {
      newErrors.companyName = 'Company name is required';
    }
    if (!formData.industryName.trim()) {
      newErrors.industryName = 'Industry name is required';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSave = async () => {
    if (!validateForm()) {
      return;
    }

    setIsSaving(true);
    
    try {
      // Call the real profile update API
      const response = await profileService.updateProfile(formData);
      
      if (response.success) {
        console.log('Profile updated successfully:', response.message);
        setIsEditing(false);
        setErrors({});
        
        // Show success message (you could add a toast notification here)
        alert('Profile updated successfully!');
      } else {
        throw new Error(response.message || 'Failed to update profile');
      }
    } catch (error) {
      console.error('Failed to update profile:', error);
      setErrors({ general: error.message || 'Failed to update profile. Please try again.' });
    } finally {
      setIsSaving(false);
    }
  };

  const handleCancel = () => {
    setFormData({
      firstName: user?.firstName || user?.first_name || '',
      lastName: user?.lastName || user?.last_name || '',
      email: user?.email || '',
      companyName: user?.companyName || user?.company_name || '',
      industryName: user?.industryName || user?.industry_name || '',
      designation: user?.designation || '',
      gender: user?.gender || ''
    });
    setErrors({});
    setIsEditing(false);
  };

  return (
    <div className="user-profile">
      <div className="profile-header">
        <h1>User Profile</h1>
        <p>Manage your account information and preferences</p>
      </div>

      <div className="profile-content">
        <div className="profile-card">
          <div className="profile-card-header">
            <h2>Personal Information</h2>
            {!isEditing && (
              <button 
                onClick={() => setIsEditing(true)} 
                className="btn btn-primary edit-btn"
              >
                Edit Profile
              </button>
            )}
          </div>

          {errors.general && (
            <div className="error-message global-error">
              {errors.general}
            </div>
          )}

          <div className="profile-form">
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="firstName" className="form-label">
                  First Name *
                </label>
                <input
                  type="text"
                  id="firstName"
                  name="firstName"
                  value={formData.firstName}
                  onChange={handleInputChange}
                  className={`form-input ${errors.firstName ? 'error' : ''}`}
                  placeholder="Enter your first name"
                  disabled={!isEditing}
                />
                {errors.firstName && (
                  <span className="error-message">{errors.firstName}</span>
                )}
              </div>

              <div className="form-group">
                <label htmlFor="lastName" className="form-label">
                  Last Name *
                </label>
                <input
                  type="text"
                  id="lastName"
                  name="lastName"
                  value={formData.lastName}
                  onChange={handleInputChange}
                  className={`form-input ${errors.lastName ? 'error' : ''}`}
                  placeholder="Enter your last name"
                  disabled={!isEditing}
                />
                {errors.lastName && (
                  <span className="error-message">{errors.lastName}</span>
                )}
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="email" className="form-label">
                Email Address *
              </label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                className={`form-input ${errors.email ? 'error' : ''}`}
                placeholder="Enter your email address"
                disabled={!isEditing}
              />
              {errors.email && (
                <span className="error-message">{errors.email}</span>
              )}
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="companyName" className="form-label">
                  Company Name *
                </label>
                <input
                  type="text"
                  id="companyName"
                  name="companyName"
                  value={formData.companyName}
                  onChange={handleInputChange}
                  className={`form-input ${errors.companyName ? 'error' : ''}`}
                  placeholder="Enter your company name"
                  disabled={!isEditing}
                />
                {errors.companyName && (
                  <span className="error-message">{errors.companyName}</span>
                )}
              </div>

              <div className="form-group">
                <label htmlFor="industryName" className="form-label">
                  Industry Name *
                </label>
                <input
                  type="text"
                  id="industryName"
                  name="industryName"
                  value={formData.industryName}
                  onChange={handleInputChange}
                  className={`form-input ${errors.industryName ? 'error' : ''}`}
                  placeholder="Enter your industry"
                  disabled={!isEditing}
                />
                {errors.industryName && (
                  <span className="error-message">{errors.industryName}</span>
                )}
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="designation" className="form-label">
                  Designation
                </label>
                <input
                  type="text"
                  id="designation"
                  name="designation"
                  value={formData.designation}
                  onChange={handleInputChange}
                  className="form-input"
                  placeholder="Enter your designation"
                  disabled={!isEditing}
                />
              </div>

              <div className="form-group">
                <label htmlFor="gender" className="form-label">
                  Gender
                </label>
                <select
                  id="gender"
                  name="gender"
                  value={formData.gender}
                  onChange={handleInputChange}
                  className="form-input"
                  disabled={!isEditing}
                >
                  <option value="">Select gender</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                  <option value="prefer-not-to-say">Prefer not to say</option>
                </select>
              </div>
            </div>

            {isEditing && (
              <div className="profile-actions">
                <button
                  onClick={handleSave}
                  className="btn btn-primary save-btn"
                  disabled={isSaving}
                >
                  {isSaving ? 'Saving...' : 'Save Changes'}
                </button>
                <button
                  onClick={handleCancel}
                  className="btn btn-secondary cancel-btn"
                  disabled={isSaving}
                >
                  Cancel
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Account Security Section */}
        <div className="profile-card">
          <div className="profile-card-header">
            <h2>Account Security</h2>
          </div>
          <div className="security-info">
            <p>Your account is secured with industry-standard encryption.</p>
            <div className="security-features">
              <div className="security-feature">
                <span className="security-icon">🔒</span>
                <span>Two-factor authentication available</span>
              </div>
              <div className="security-feature">
                <span className="security-icon">🛡️</span>
                <span>Regular security updates</span>
              </div>
              <div className="security-feature">
                <span className="security-icon">📧</span>
                <span>Email notifications for account changes</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserProfile; 