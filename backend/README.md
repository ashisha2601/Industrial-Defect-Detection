# Defect AI Backend - FastAPI + MongoDB

A robust FastAPI backend for industrial defect detection with MongoDB database, JWT authentication, and comprehensive customer management.

## 🚀 Features

- **FastAPI Framework**: Modern, fast web framework with automatic API documentation
- **MongoDB Integration**: Async MongoDB driver with connection pooling and indexing
- **JWT Authentication**: Secure token-based authentication system
- **Customer Management**: Complete customer lifecycle management
- **File Upload**: Secure image upload with validation and storage
- **Defect Analysis**: Comprehensive defect tracking and analytics
- **RESTful API**: Well-structured REST endpoints with proper error handling
- **Async Operations**: High-performance async/await pattern throughout

## 🏗️ Architecture

```
backend/
├── config/           # Configuration and settings
├── database/         # MongoDB connection and utilities
├── models/           # Pydantic data models and schemas
├── routes/           # API route handlers
├── utils/            # Authentication and utility functions
├── uploads/          # File storage directory
├── main.py           # FastAPI application entry point
├── start_server.py   # Server startup script
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## 📋 Prerequisites

- **Python 3.8+**
- **MongoDB 4.4+** (local or cloud instance)
- **pip** package manager

## 🛠️ Installation

### 1. Clone and Navigate
```bash
cd backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
# Copy example environment file
cp env.example .env

# Edit .env with your configuration
nano .env
```

### 5. MongoDB Setup
```bash
# Start MongoDB (if local)
mongod

# Or use MongoDB Atlas (cloud)
# Update MONGODB_URL in .env
```

## ⚙️ Configuration

### Environment Variables (.env)
```bash
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=defect_ai_db

# JWT Security
SECRET_KEY=your-super-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_IMAGE_TYPES=["image/jpeg","image/png","image/jpg"]

# Server
DEBUG=true
HOST=0.0.0.0
PORT=8000
```

## 🚀 Running the Server

### Option 1: Using the Startup Script
```bash
python start_server.py
```

### Option 2: Direct Uvicorn
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using Python
```bash
python main.py
```

## 📚 API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🔐 Authentication

### JWT Token Flow
1. **Register**: `POST /api/auth/register`
2. **Login**: `POST /api/auth/login`
3. **Use Token**: Include `Authorization: Bearer <token>` header
4. **Refresh**: `POST /api/auth/refresh`

### Protected Endpoints
All customer-specific endpoints require valid JWT tokens:
```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - Customer registration
- `POST /api/auth/login` - Customer login
- `GET /api/auth/me` - Get current customer info
- `POST /api/auth/refresh` - Refresh access token

### Customer Management
- `GET /api/customers/profile` - Get customer profile
- `PUT /api/customers/profile` - Update customer profile
- `GET /api/customers/usage` - Get usage statistics
- `GET /api/customers/defects` - List customer defects
- `DELETE /api/customers/account` - Delete account

### Defect Analysis
- `POST /api/defects/` - Create defect analysis
- `GET /api/defects/{id}` - Get specific defect
- `GET /api/defects/` - List defects with filters
- `DELETE /api/defects/{id}` - Delete defect
- `GET /api/defects/stats/summary` - Get defect summary

### File Uploads
- `POST /api/uploads/image` - Upload image
- `GET /api/uploads/image/{filename}` - Get uploaded image
- `GET /api/uploads/list` - List uploads
- `DELETE /api/uploads/image/{filename}` - Delete image

## 🗄️ Database Schema

### Collections

#### customers
```javascript
{
  _id: ObjectId,
  customerId: String,           // Unique identifier
  email: String,                // Login email
  passwordHash: String,         // Encrypted password
  companyName: String,          // Company name
  industry: String,             // Industry type
  contactPerson: Object,        // Contact details
  subscriptionPlan: String,     // Plan type
  subscriptionStatus: String,   // Active/Suspended/Expired
  monthlyUploads: Number,       // Current month count
  monthlyUploadLimit: Number,   // Plan limit
  totalImagesAnalyzed: Number,  // Lifetime count
  createdAt: Date,
  updatedAt: Date
}
```

#### defects
```javascript
{
  _id: ObjectId,
  customerId: String,           // Customer reference
  imageId: String,              // Image identifier
  originalImage: String,        // Image path
  analysisResults: Object,      // Defect analysis data
  uploadedAt: Date,
  analyzedAt: Date,
  processingTime: Number        // Analysis time
}
```

#### uploads
```javascript
{
  _id: ObjectId,
  customerId: String,           // Customer reference
  filename: String,             // Unique filename
  originalFilename: String,     // Original filename
  filePath: String,             // Storage path
  fileSize: Number,             // File size in bytes
  contentType: String,          // MIME type
  uploadedAt: Date,
  status: String                // Upload status
}
```

## 🔒 Security Features

- **Password Hashing**: Bcrypt with salt
- **JWT Tokens**: Secure token-based authentication
- **Input Validation**: Pydantic models with validation
- **File Type Validation**: Image format and size validation
- **Customer Isolation**: Data separation between customers
- **Rate Limiting**: Monthly upload limits per customer

## 📈 Performance Features

- **Async Operations**: Non-blocking I/O throughout
- **Connection Pooling**: MongoDB connection optimization
- **Database Indexing**: Optimized queries with proper indexes
- **File Streaming**: Efficient file upload/download
- **Pagination**: Large dataset handling

## 🧪 Testing

### Health Check
```bash
curl http://localhost:8000/health
```

### API Testing
```bash
# Test registration
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@company.com",
    "password": "TestPass123",
    "companyName": "Test Company",
    "industry": "Manufacturing",
    "contactPerson": {
      "firstName": "John",
      "lastName": "Doe",
      "phone": "1234567890",
      "role": "Manager"
    }
  }'
```

## 🚀 Deployment

### Production Considerations
1. **Environment Variables**: Use proper production secrets
2. **MongoDB**: Use MongoDB Atlas or production MongoDB instance
3. **HTTPS**: Enable SSL/TLS encryption
4. **Load Balancing**: Use reverse proxy (Nginx)
5. **Monitoring**: Add logging and health checks
6. **Backup**: Regular database backups

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Check the API documentation at `/docs`
- Review the logs for error details
- Ensure MongoDB is running and accessible
- Verify environment variables are set correctly

## 🔄 Updates

- **v1.0.0**: Initial release with core functionality
- Authentication and customer management
- Defect analysis and file upload
- MongoDB integration and API endpoints 