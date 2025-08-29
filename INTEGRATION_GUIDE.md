# 🔗 Frontend-Backend Integration Guide

## 🎯 **Integration Complete!**

Your React frontend is now fully connected to the FastAPI backend with MongoDB. Here's what we've built:

## 🏗️ **Architecture Overview**

```
React Frontend (Port 3000) ←→ FastAPI Backend (Port 8000) ←→ MongoDB
```

### **Frontend Components**
- **Authentication System**: Login/Register with JWT tokens
- **Protected Routes**: Dashboard only accessible after login
- **API Integration**: Axios with interceptors for auth
- **State Management**: React Context for user state
- **File Upload**: Integrated with backend upload API

### **Backend API**
- **JWT Authentication**: Secure token-based auth
- **Customer Management**: Complete user lifecycle
- **File Upload**: Secure image storage and validation
- **Defect Analysis**: Data storage and retrieval
- **MongoDB Integration**: Persistent data storage

## 🚀 **How to Test the Integration**

### **1. Start Both Servers**

#### **Backend (Terminal 1)**
```bash
cd backend
source venv/bin/activate
python start_server.py
```
**Expected Output**: Server running on http://localhost:8000

#### **Frontend (Terminal 2)**
```bash
cd defect-detection-app
npm start
```
**Expected Output**: React app running on http://localhost:3000

### **2. Test the Flow**

1. **Open Browser**: Navigate to http://localhost:3000
2. **Auto-redirect**: You'll be redirected to `/login`
3. **Create Account**: Click "Don't have an account? Sign up"
4. **Fill Form**: Complete registration with company details
5. **Auto-login**: After registration, you'll be logged in
6. **Dashboard**: Access the main defect detection dashboard
7. **Upload Image**: Test file upload functionality
8. **View Results**: See simulated defect analysis results

## 🔐 **Authentication Flow**

### **Registration Process**
```
User Input → React Form → FastAPI /api/auth/register → MongoDB → JWT Token → Auto-login
```

### **Login Process**
```
User Credentials → React Form → FastAPI /api/auth/login → JWT Validation → Dashboard Access
```

### **Token Management**
- **Access Token**: Stored in localStorage
- **Auto-refresh**: Handled by axios interceptors
- **Logout**: Clears all tokens and redirects to login

## 📡 **API Integration Details**

### **API Service (`src/services/api.js`)**
- **Base URL**: Configurable via environment variables
- **Interceptors**: Automatic token handling
- **Error Handling**: Centralized error management
- **File Upload**: Multipart form data support

### **Endpoints Used**
```javascript
// Authentication
POST /api/auth/register    // User registration
POST /api/auth/login       // User login
GET  /api/auth/me         // Get current user

// File Upload
POST /api/uploads/image    // Upload image file
GET  /api/uploads/list    // List user uploads

// Customer Management
GET  /api/customers/profile // User profile
PUT  /api/customers/profile // Update profile
```

## 🎨 **UI Components**

### **Login Component**
- **Dual Mode**: Login/Register toggle
- **Form Validation**: Client-side validation
- **Error Handling**: Display backend errors
- **Responsive Design**: Mobile-friendly layout

### **Dashboard Component**
- **Protected Route**: Only accessible after authentication
- **User Info**: Display company and contact details
- **Navigation**: Sidebar with logout functionality
- **Theme Support**: Dark/light mode toggle

### **Upload Area**
- **Drag & Drop**: Modern file upload interface
- **Progress Tracking**: Upload progress indicator
- **Result Display**: Defect analysis results
- **Error Handling**: User-friendly error messages

## 🔧 **Configuration Files**

### **Frontend Environment**
```bash
# .env.local (create this file)
REACT_APP_API_URL=http://localhost:8000
```

### **Backend Environment**
```bash
# backend/.env
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=defect_ai_db
SECRET_KEY=your-secret-key
DEBUG=true
```

## 🧪 **Testing Scenarios**

### **1. New User Registration**
- Navigate to login page
- Click "Sign up" button
- Fill company information
- Submit and verify auto-login

### **2. Existing User Login**
- Use registered credentials
- Verify JWT token storage
- Check dashboard access

### **3. File Upload**
- Drag & drop image file
- Monitor upload progress
- View analysis results
- Test error handling

### **4. Authentication Persistence**
- Refresh browser page
- Verify user stays logged in
- Test logout functionality

## 🚨 **Common Issues & Solutions**

### **1. CORS Errors**
**Problem**: Frontend can't connect to backend
**Solution**: Backend CORS is configured for localhost:3000

### **2. MongoDB Connection**
**Problem**: Backend fails to start
**Solution**: Ensure MongoDB is running on port 27017

### **3. Port Conflicts**
**Problem**: Port 8000 or 3000 already in use
**Solution**: Kill existing processes or change ports

### **4. Authentication Errors**
**Problem**: Login/register fails
**Solution**: Check backend logs for detailed error messages

## 🔄 **Next Steps for Enhancement**

### **1. Real Defect Detection**
- Replace simulation with actual AI/ML models
- Integrate with computer vision APIs
- Add real-time analysis capabilities

### **2. Enhanced Features**
- User profile management
- Defect history and analytics
- Export functionality
- Email notifications

### **3. Production Deployment**
- Environment configuration
- Security hardening
- Performance optimization
- Monitoring and logging

## 📚 **API Documentation**

Once the backend is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🎉 **Success Indicators**

✅ **Frontend loads without errors**  
✅ **Login/Register forms work**  
✅ **Dashboard accessible after auth**  
✅ **File upload functional**  
✅ **Backend API responding**  
✅ **MongoDB connection active**  

## 🆘 **Troubleshooting**

### **Check Backend Status**
```bash
curl http://localhost:8000/health
```

### **Check Frontend Console**
- Open browser DevTools
- Look for JavaScript errors
- Check Network tab for API calls

### **Check Backend Logs**
- Monitor terminal running backend
- Look for error messages
- Verify MongoDB connection

### **Database Issues**
```bash
# Check MongoDB status
brew services list | grep mongodb

# Start MongoDB if stopped
brew services start mongodb-community
```

## 🚀 **Ready to Deploy!**

Your full-stack application is now ready for:
- **Development**: Continue building features
- **Testing**: Comprehensive testing suite
- **Staging**: Pre-production environment
- **Production**: Live deployment

The integration provides a solid foundation for industrial defect detection with modern web technologies! 