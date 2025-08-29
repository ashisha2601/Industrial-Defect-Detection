# 🚀 Quick Start Guide - Defect AI Backend

## ✅ Prerequisites Check

All dependencies are installed and working! Run this to verify:
```bash
python test_imports.py
```

## 🗄️ MongoDB Setup

### Option 1: Local MongoDB
```bash
# Install MongoDB (macOS with Homebrew)
brew install mongodb-community

# Start MongoDB service
brew services start mongodb-community

# Or start manually
mongod --config /usr/local/etc/mongod.conf
```

### Option 2: MongoDB Atlas (Cloud)
1. Go to [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create free cluster
3. Get connection string
4. Update `.env` file with your connection string

## ⚙️ Configuration

1. **Copy environment file:**
   ```bash
   cp env.example .env
   ```

2. **Edit `.env` file:**
   ```bash
   # MongoDB
   MONGODB_URL=mongodb://localhost:27017
   MONGODB_DATABASE=defect_ai_db
   
   # JWT Security (CHANGE THIS!)
   SECRET_KEY=your-super-secret-key-change-this-in-production
   
   # Server
   DEBUG=true
   HOST=0.0.0.0
   PORT=8000
   ```

## 🚀 Start the Server

### Option 1: Using startup script
```bash
python start_server.py
```

### Option 2: Direct uvicorn
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using Python
```bash
python main.py
```

## 📚 API Documentation

Once running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Test the API

### 1. Health Check
```bash
curl http://localhost:8000/health
```

### 2. Register a Customer
```bash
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

### 3. Login
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@company.com",
    "password": "TestPass123"
  }'
```

## 🔧 Troubleshooting

### Common Issues:

1. **MongoDB Connection Failed**
   - Ensure MongoDB is running
   - Check connection string in `.env`
   - Verify MongoDB port (default: 27017)

2. **Port Already in Use**
   - Change port in `.env` file
   - Kill existing process: `lsof -ti:8000 | xargs kill -9`

3. **Import Errors**
   - Activate virtual environment: `source venv/bin/activate`
   - Reinstall dependencies: `pip install -r requirements.txt`

4. **Permission Errors**
   - Ensure `uploads/` directory exists
   - Check file permissions

## 📁 Project Structure

```
backend/
├── config/           # Configuration settings
├── database/         # MongoDB connection
├── models/           # Pydantic schemas
├── routes/           # API endpoints
├── utils/            # Authentication utilities
├── uploads/          # File storage
├── main.py           # FastAPI app
├── start_server.py   # Startup script
├── requirements.txt  # Dependencies
└── .env             # Environment variables
```

## 🔒 Security Notes

- **NEVER** commit `.env` file to version control
- Change `SECRET_KEY` in production
- Use strong passwords
- Enable HTTPS in production
- Set up proper firewall rules

## 🚀 Next Steps

1. **Frontend Integration**: Connect React app to backend
2. **Defect Detection**: Implement AI/ML models
3. **Production Deployment**: Set up production environment
4. **Monitoring**: Add logging and metrics
5. **Testing**: Write comprehensive tests

## 📞 Support

- Check API docs at `/docs`
- Review logs for errors
- Ensure all services are running
- Verify configuration in `.env` 