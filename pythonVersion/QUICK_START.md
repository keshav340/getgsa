# GetGSA Python - Quick Reference

## 🚀 Instant Commands

```bash
# Setup (first time only)
./setup.sh

# Start application
./start.sh

# Stop application
./stop.sh

# Run database migrations
python manage.py migrate

# Access application
open http://localhost:3000
```

---

## 📡 API Quick Reference

### Health Check
```bash
curl http://localhost:3000/api/healthz
```

### Upload Document
```bash
curl -X POST \
  -F "document=@file.pdf" \
  http://localhost:3000/api/ingest
```

### Analyze Document
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"request_id":"<uuid>"}' \
  http://localhost:3000/api/analyze
```

---

## 🔧 Configuration

### Environment Variables (.env)
```bash
PORT=3000
FLASK_ENV=development
DATABASE_PATH=./data/getgsa.db
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
CONFIDENCE_THRESHOLD=0.8
MAX_FILE_SIZE_MB=10
```

---

## 🗂️ Project Structure

```
pythonVersion/
├── app.py              # Main application
├── manage.py           # Database CLI
├── config/             # Configuration
├── src/
│   ├── routes/        # API endpoints
│   ├── services/      # Business logic
│   ├── db/            # Database layer
│   ├── middleware/    # HTTP middleware
│   └── utils/         # Utilities
├── public/            # Frontend
├── data/              # Database
└── logs/              # Log files
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src

# Specific test
pytest tests/test_redaction.py
```

---

## 🐳 Docker

```bash
# Start with Docker
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## 🐛 Troubleshooting

### Port in use
```bash
lsof -ti:3000 | xargs kill -9
```

### Ollama not running
```bash
ollama serve
ollama pull llama3.2
```

### Database issues
```bash
rm -rf data/getgsa.db*
python manage.py migrate
```

### Virtual environment
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

## 📊 Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Flask 3.0 |
| Database | SQLite + SQLAlchemy |
| AI/LLM | Ollama (llama3.2) |
| Vector Store | In-memory |
| PDF Parser | PyPDF2 |
| DOCX Parser | python-docx |
| Frontend | Vanilla JS + TailwindCSS |
| Testing | Pytest |
| Server | Gunicorn |

---

## 🔐 Security Features

- ✅ PII redaction (emails, phones, SSNs)
- ✅ Rate limiting (100 req/hour)
- ✅ Security headers (Talisman)
- ✅ Input validation (Marshmallow)
- ✅ SQL injection prevention (SQLAlchemy)
- ✅ File size limits (10MB)
- ✅ CORS configuration
- ✅ Error handling

---

## 📈 GSA Rules (R1-R5)

| Rule | Requirement | Severity |
|------|------------|----------|
| R1 | Valid UEI (12-char) | Critical |
| R2 | NAICS → SIN mapping | High |
| R3 | Contract ≥ $25,000 | Critical |
| R4 | Labor category details | High |
| R5 | PII redaction | Critical |

---

## 💻 Development

```bash
# Run with auto-reload
FLASK_DEBUG=True python app.py

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type check
mypy src/
```

---

## 📦 Dependencies

### Core
- Flask 3.0.0
- SQLAlchemy 2.0.23
- requests 2.31.0

### Document Processing
- PyPDF2 3.0.1
- python-docx 1.1.0

### Security
- Flask-Talisman 1.1.0
- Flask-CORS 4.0.0
- Flask-Limiter 3.5.0

### Validation
- marshmallow 3.20.1

### Production
- gunicorn 21.2.0

---

## 🎯 Key Differences from Node.js

| Feature | Node.js | Python |
|---------|---------|--------|
| Web Framework | Express.js | Flask |
| Type System | TypeScript | Type hints |
| ORM | better-sqlite3 | SQLAlchemy |
| HTTP Client | axios | requests |
| Validation | joi | marshmallow |
| Testing | jest | pytest |
| Server | Node | Gunicorn |

---

## ⚡ Performance Tips

1. Use Gunicorn with 4+ workers in production
2. Add Redis for caching
3. Upgrade to PostgreSQL for scale
4. Use smaller LLM models for speed
5. Implement connection pooling
6. Add database indexes
7. Enable gzip compression

---

## 📚 Documentation

- **README.md** - Getting started guide
- **PROJECT_GUIDE.md** - Comprehensive developer guide
- **TESTING.md** - Testing documentation
- **MIGRATION_COMPLETE.md** - Migration summary
- **This file** - Quick reference

---

## 🔗 Useful Links

- [Flask Docs](https://flask.palletsprojects.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [Ollama Docs](https://ollama.ai/docs)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Pytest Docs](https://docs.pytest.org/)

---

## 📞 Need Help?

1. Check `logs/combined.log` for errors
2. Run health check: `curl http://localhost:3000/api/healthz`
3. Verify Ollama: `curl http://localhost:11434/api/tags`
4. Check project docs: `README.md`, `PROJECT_GUIDE.md`

---

**Ready to use!** 🎉
