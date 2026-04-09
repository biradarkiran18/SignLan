# Vaani-Verse: AI-Powered Sign Language Recognition Platform

[![GitHub Stars](https://img.shields.io/github/stars/biradarkiran18/SignLan?style=social)](https://github.com/biradarkiran18/SignLan)
[![GitHub License](https://img.shields.io/github/license/biradarkiran18/SignLan)](LICENSE)
[![Made with Love](https://img.shields.io/badge/Made%20with-❤️-red)](https://github.com/biradarkiran18/SignLan)

**Vaani-Verse** is a comprehensive AI-powered platform for learning and recognizing sign language gestures in real-time. It combines machine learning, real-time processing, and gamification to create an engaging educational experience.

---

## 🎯 Features

### 🎥 Real-Time Gesture Recognition
- **Live webcam capture** with MediaPipe Holistic (55-point landmark extraction)
- **Real-time inference** via WebSocket (<50ms latency)
- **ONNX-optimized** ML model for fast predictions
- **300 gesture classes** (alphabet A-Z, numbers 0-9, phrases)
- **Confidence scoring** with top-5 predictions

### 📚 Learning Module
- **69 interactive lessons** organized by difficulty
- **Quiz system** with instant feedback
- **Progress tracking** with visual indicators
- **Gesture dictionary** with 300 signs

### 🏆 Gamification System
- **XP reward system** with streak multipliers
- **Achievement badges** (8 unlockable)
- **Global leaderboard** with real-time rankings
- **Daily challenges** and missions

### 🔐 Security & Authentication
- **JWT-based authentication** (HS256)
- **bcrypt password hashing**
- **CORS protection** and security headers
- **Protected WebSocket connections**

---

## 🏗️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18, Vite, Tailwind CSS, Framer Motion | Interactive UI |
| **Backend** | FastAPI, SQLAlchemy 2.0 async, Alembic | REST API & ORM |
| **ML** | PyTorch, ONNX Runtime, MediaPipe | Model & inference |
| **Database** | PostgreSQL 15, Redis 7 | Storage & cache |
| **DevOps** | Docker Compose, GitHub Actions | CI/CD & deployment |
| **Monitoring** | Prometheus, Grafana, Loki | Metrics & logs |

---

## 📦 Project Structure

```
signlan/
├── backend/                      # FastAPI application
│   ├── app/
│   │   ├── routers/             # 24 REST endpoints
│   │   ├── models/              # 7 database models
│   │   ├── core/                # Config, security
│   │   └── ml/                  # ONNX pipeline
│   ├── tests/                   # Test suite
│   └── requirements.txt
│
├── frontend/                     # React application
│   ├── src/components/          # 12 reusable components
│   └── package.json
│
├── ml_training/                 # ML training pipeline
│   ├── train.py                # Training loop
│   ├── preprocess.py           # Data augmentation
│   └── export_onnx.py          # ONNX export
│
├── .github/workflows/           # CI/CD pipeline
├── docker-compose.yml           # Development
├── docker-compose.prod.yml      # Production
└── pytest.ini                   # Test config
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose (or Python 3.11+, Node 18+)

### Development

```bash
# Clone repository
git clone https://github.com/biradarkiran18/SignLan.git
cd signlan

# Setup environment
cp .env.example .env

# Start services
docker-compose up -d

# Seed database
docker exec signlan_api python seed_db.py

# Access
- Frontend: http://localhost:3000
- API: http://localhost:8000/docs
- Monitor: http://localhost:3001
```

### Local Setup (Without Docker)

**Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

**ML Training**:
```bash
cd ml_training
pip install -r requirements.txt
python train.py
python export_onnx.py
```

---

## 📊 Key Statistics

| Metric | Value |
|--------|-------|
| **Total Code** | 9,600+ LOC |
| **Frontend Components** | 12 |
| **REST Endpoints** | 24 |
| **Database Models** | 7 |
| **ML Model Gestures** | 300 |
| **Test Coverage** | 80%+ |
| **Lessons** | 69 |
| **Achievement Badges** | 8 |

---

## 🧪 Testing

```bash
# All tests with coverage
pytest backend/ -v --cov=backend/app --cov-fail-under=80

# Specific tests
pytest backend/test_e2e.py::TestAuthEndpoints -v

# Frontend
cd frontend && npm test
```

---

## 📈 Performance

- **API Response**: <200ms p95
- **WebSocket Latency**: <50ms p95
- **ML Inference**: <15ms
- **Concurrent Users**: 1000+
- **Model Size**: 15MB (ONNX)

---

## 📚 Documentation

- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Production setup
- [PHASE2_SUMMARY.md](PHASE2_SUMMARY.md) - REST API (24 endpoints)
- [PHASE3_SUMMARY.md](PHASE3_SUMMARY.md) - ML training
- [PHASE4_SUMMARY.md](PHASE4_SUMMARY.md) - WebSocket pipeline
- [PHASE5_SUMMARY.md](PHASE5_SUMMARY.md) - Frontend UI
- [PHASE6_SUMMARY.md](PHASE6_SUMMARY.md) - Gamification
- [PHASE7_SUMMARY.md](PHASE7_SUMMARY.md) - Testing & CI/CD

---

## 🔄 CI/CD Pipeline

9-stage GitHub Actions workflow:
1. Code Quality (linting, formatting)
2. Backend Tests (pytest, 80% coverage)
3. ML Tests (module validation)
4. Frontend Tests (build validation)
5. Docker Validation (image build)
6. Security Scanning (Trivy, Safety)
7. Integration Tests (E2E)
8. Deploy Staging (develop branch)
9. Deploy Production (tagged release)

---

## 🐳 Docker Services

**Development**: 4 services  
**Production**: 9 services (with monitoring stack)

Production includes: PostgreSQL, Redis, API, Frontend, Nginx, Prometheus, Grafana, Loki, Promtail

---

## 🔐 Security

✅ JWT authentication (HS256)  
✅ bcrypt password hashing  
✅ CORS & security headers  
✅ HTTPS/TLS support  
✅ Rate limiting  
✅ SQL injection prevention  
✅ CSRF protection  

---

## 📞 Support

- [GitHub Issues](https://github.com/biradarkiran18/SignLan/issues)
- [GitHub Discussions](https://github.com/biradarkiran18/SignLan/discussions)
- Documentation in [docs/](docs/) folder

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file

---

**Made with ❤️ for Sign Language Learners**

Last Updated: April 9, 2026

## License

MIT
