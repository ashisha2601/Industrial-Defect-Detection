# 🏭 Industrial Defect Detection System

A comprehensive AI-powered system for detecting defects in industrial products using deep learning models. Built with FastAPI backend and React frontend, featuring real-time defect detection and operational impact prediction.

## 🌟 Features

- **Multi-Category Defect Detection**: Supports 15 industrial categories (bottle, cable, capsule, carpet, etc.)
- **Real-time Analysis**: Fast defect detection with confidence scoring
- **Impact Prediction**: LSTM-based operational impact assessment
- **User Authentication**: Secure customer registration and login system
- **Modern UI**: Responsive React frontend with real-time results
- **RESTful API**: Comprehensive FastAPI backend with automatic documentation
- **Database Integration**: MongoDB for user and analysis data storage

## 🏗️ Architecture

```
├── backend/          # FastAPI backend
│   ├── routes/       # API endpoints
│   ├── models/       # Pydantic schemas
│   ├── services/     # ML and business logic
│   ├── database/     # MongoDB connection
│   └── utils/        # Authentication utilities
├── frontend/         # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── context/
└── saved_models/     # Pre-trained models (Git LFS)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 14+
- MongoDB (local or Atlas)
- Git LFS (for model files)

### 1. Clone Repository

```bash
git clone https://github.com/ashisha2601/Industrial-Defect-Detection.git
cd Industrial-Defect-Detection
```

### 2. Download Dataset

**⚠️ Important**: The MVTec Anomaly Detection dataset (4.9GB) is not included in this repository due to size constraints.

Download it manually:

```bash
# Create the dataset directory
mkdir -p "Defect Detection and Operational Impact/mvtec-ad"

# Download from official source
# Visit: https://www.mvtec.com/company/research/datasets/mvtec-ad/
# Or use wget/curl if direct links are available
```

Expected structure after download:
```
Defect Detection and Operational Impact/mvtec-ad/
├── bottle/
├── cable/
├── capsule/
├── carpet/
├── grid/
├── hazelnut/
├── leather/
├── metal_nut/
├── pill/
├── screw/
├── tile/
├── toothbrush/
├── transistor/
├── wood/
└── zipper/
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp env.example .env
# Edit .env with your MongoDB connection and other settings

# Start server
python main.py
```

### 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 5. Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📊 Supported Categories

The system supports defect detection for these industrial categories:

| Category | Defect Types | Model Size |
|----------|-------------|------------|
| Bottle | broken_large, broken_small, contamination | ~50MB |
| Cable | bent_wire, cable_swap, combined, cut_inner_insulation, etc. | ~45MB |
| Capsule | crack, faulty_imprint, poke, scratch, squeeze | ~42MB |
| Carpet | color, cut, hole, metal_contamination, thread | ~48MB |
| Grid | bent, broken, glue, metal_contamination, thread | ~38MB |
| Hazelnut | crack, cut, hole, print | ~44MB |
| ... | ... | ... |

## 🔧 Configuration

### Environment Variables

```bash
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=defect_ai_db

# JWT Security
SECRET_KEY=your-super-secret-key-change-this-in-production

# Server
DEBUG=true
HOST=0.0.0.0
PORT=8000
```

### Model Configuration

Models are automatically loaded based on the selected category. Pre-trained models are stored using Git LFS.

## 🧪 API Usage

### Authentication

```bash
# Register
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@company.com",
    "password": "TestPass123",
    "companyName": "Test Company",
    "industry": "Manufacturing"
  }'

# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@company.com", "password": "TestPass123"}'
```

### Defect Detection

```bash
# Upload and analyze image
curl -X POST "http://localhost:8000/api/ml/detect" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@path/to/image.jpg" \
  -F "category=bottle"
```

## 🛠️ Development

### Backend Development

```bash
cd backend
source venv/bin/activate

# Run with hot reload
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Run tests
python -m pytest tests/

# Check code quality
black .
flake8 .
```

### Frontend Development

```bash
cd frontend

# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test
```

## 📦 Deployment

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build
```

### Production Deployment

1. **Environment Setup**:
   - Set `DEBUG=false`
   - Use strong `SECRET_KEY`
   - Configure production MongoDB
   - Set up HTTPS

2. **Model Optimization**:
   - Models are optimized for inference
   - Consider GPU acceleration for large-scale deployment

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check `/docs` endpoint for API documentation
- **Issues**: Report bugs via GitHub Issues
- **Discussions**: Use GitHub Discussions for questions

## 🙏 Acknowledgments

- **MVTec Software**: For the MVTec Anomaly Detection dataset
- **FastAPI**: For the excellent web framework
- **React**: For the frontend framework
- **PyTorch**: For deep learning capabilities

## 📈 Roadmap

- [ ] Support for custom model training
- [ ] Real-time video stream processing
- [ ] Advanced analytics dashboard
- [ ] Mobile app development
- [ ] Multi-language support
- [ ] Cloud deployment guides

---

⭐ **Star this repo** if you find it helpful!
