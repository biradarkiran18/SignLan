# Vaani-Verse Sign Language Interpretation Platform

A full-stack, real-time sign language interpretation and learning platform using React, FastAPI, PyTorch, and MediaPipe.

## Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Zustand, Framer Motion
- **Backend**: FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL, Redis
- **ML**: PyTorch (LSTM + Attention), MediaPipe, ONNX Runtime
- **DevOps**: Docker Compose, Nginx, GitHub Actions

## Project Structure

```
vaaniverse/
├── frontend/           # React SPA
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── store/
│   │   └── api/
│   └── package.json
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── ml/
│   │   └── core/
│   ├── tests/
│   ├── alembic/
│   └── requirements.txt
├── ml_training/       # Offline model training
│   ├── train.py
│   ├── data/
│   └── notebooks/
├── docker/
│   ├── Dockerfile.backend
│   └── Dockerfile.frontend
├── docker-compose.yml
└── nginx/
```

## Quick Start

1. **Clone and setup**:
   ```bash
   cd /path/to/signlan
   cp .env.example .env
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **Access**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Development

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm run test
```

## License

MIT
