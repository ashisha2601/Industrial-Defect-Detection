// Email validation
export const validateEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!email) {
    return 'Email is required';
  }
  if (!emailRegex.test(email)) {
    return 'Please enter a valid email address';
  }
  return null;
};

// Password validation
export const validatePassword = (password) => {
  if (!password) {
    return 'Password is required';
  }
  if (password.length < 8) {
    return 'Password must be at least 8 characters long';
  }
  if (!/(?=.*[a-z])/.test(password)) {
    return 'Password must contain at least one lowercase letter';
  }
  if (!/(?=.*[A-Z])/.test(password)) {
    return 'Password must contain at least one uppercase letter';
  }
  if (!/(?=.*\d)/.test(password)) {
    return 'Password must contain at least one number';
  }
  if (!/(?=.*[@$!%*?&])/.test(password)) {
    return 'Password must contain at least one special character (@$!%*?&)';
  }
  return null;
};

// Name validation
export const validateName = (name, fieldName = 'Name') => {
  if (!name) {
    return `${fieldName} is required`;
  }
  if (name.length < 2) {
    return `${fieldName} must be at least 2 characters long`;
  }
  if (name.length > 50) {
    return `${fieldName} must be less than 50 characters`;
  }
  if (!/^[a-zA-Z\s'-]+$/.test(name)) {
    return `${fieldName} can only contain letters, spaces, hyphens, and apostrophes`;
  }
  return null;
};

// Company name validation
export const validateCompanyName = (companyName) => {
  if (!companyName) {
    return 'Company name is required';
  }
  if (companyName.length < 2) {
    return 'Company name must be at least 2 characters long';
  }
  if (companyName.length > 100) {
    return 'Company name must be less than 100 characters';
  }
  return null;
};

// Industry name validation
export const validateIndustryName = (industryName) => {
  if (!industryName) {
    return 'Industry name is required';
  }
  if (industryName.length < 2) {
    return 'Industry name must be at least 2 characters long';
  }
  if (industryName.length > 100) {
    return 'Industry name must be less than 100 characters';
  }
  return null;
};

// Confirm password validation
export const validateConfirmPassword = (password, confirmPassword) => {
  if (!confirmPassword) {
    return 'Please confirm your password';
  }
  if (password !== confirmPassword) {
    return 'Passwords do not match';
  }
  return null;
};

// Form validation helper
export const validateForm = (formData, validationRules) => {
  const errors = {};
  
  // Debug logging
  console.log('validateForm called with:', { formData, validationRules });
  
  Object.keys(validationRules).forEach(field => {
    const value = formData[field];
    const validationRule = validationRules[field];
    
    console.log(`Validating field: ${field}, value:`, value, 'rule:', validationRule);
    
    if (typeof validationRule === 'function') {
      // Check if the validation rule expects formData as second parameter
      if (validationRule.length === 2) {
        const error = validationRule(value, formData);
        if (error) {
          errors[field] = error;
        }
      } else {
        const error = validationRule(value);
        if (error) {
          errors[field] = error;
        }
      }
    } else if (Array.isArray(validationRule)) {
      // For fields with multiple validation rules
      for (const rule of validationRule) {
        const error = rule(value, formData);
        if (error) {
          errors[field] = error;
        }
      }
    }
  });
  
  console.log('Validation result:', { isValid: Object.keys(errors).length === 0, errors });
  
  return {
    isValid: Object.keys(errors).length === 0,
    errors
  };
};

// Common validation rules for registration form
export const registrationValidationRules = {
  firstName: (value) => validateName(value, 'First name'),
  lastName: (value) => validateName(value, 'Last name'),
  email: validateEmail,
  companyName: validateCompanyName,
  industryName: validateIndustryName,
  password: validatePassword,
  confirmPassword: (value, formData) => {
    if (!formData || !formData.password) {
      return 'Password is required';
    }
    return validateConfirmPassword(formData.password, value);
  }
};

// Common validation rules for login form
export const loginValidationRules = {
  email: validateEmail,
  password: (value) => {
    if (!value) {
      return 'Password is required';
    }
    return null;
  }
}; 