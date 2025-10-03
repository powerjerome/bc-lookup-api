# BC Assessment Value Lookup API

A **production-ready FastAPI application** for BC Assessment value lookups with comprehensive error handling, logging, monitoring, and testing infrastructure.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-2.0+-green)
![Tests](https://img.shields.io/badge/Tests-135%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-85%2B%25-brightgreen)

## 🎥 **Live Demo**

Watch the complete API demonstration and testing walkthrough:

[![BC Assessment API Demo](https://img.shields.io/badge/🎬_Watch_Demo-Loom_Video-00D2AA?style=for-the-badge&logo=loom)](https://www.loom.com/share/05bc2c800cbc4149a8df100b265d6e5a?sid=e5df942b-f844-475a-aa7b-0d48c21fac46)

*See the API in action with live testing of all endpoints, bulk operations, fuzzy search, and comprehensive testing suite!*

---

## 🚀 Features

### Core Functionality
- **Multiple lookup methods**: Exact search, fuzzy matching, and bulk operations
- **Smart caching**: Configurable LRU cache for improved performance
- **Comprehensive validation**: Input sanitization and error handling
- **Statistics & analytics**: Dataset insights and performance metrics
- **Health monitoring**: Service health checks and diagnostics

### Enterprise-Ready Architecture
- **Modular design**: Clean separation of concerns with services, models, and API layers
- **Configuration management**: Environment-based settings with Pydantic
- **Structured logging**: JSON-structured logs with request tracking
- **Error handling**: Custom exceptions with detailed error responses
- **CORS support**: Cross-origin resource sharing configuration
- **API documentation**: Auto-generated OpenAPI/Swagger documentation

### Development & Testing
- **Comprehensive test suite**: 135+ unit and integration tests
- **Performance testing**: Load testing and benchmarking tools
- **Code coverage**: 85%+ test coverage with detailed reporting
- **Development tools**: Automated setup scripts and development utilities
- **Cross-platform support**: Windows, macOS, and Linux compatibility

---

## 📋 Requirements

- **Python 3.9+**
- **Dependencies**: Managed via `requirements.txt`
  - FastAPI 0.104+
  - Uvicorn (ASGI server)
  - Pydantic (data validation)
  - Pandas (data processing)
  - Structlog (logging)
  - Pytest (testing)

---

## ⚡ Quick Start

### Automated Setup (Recommended)

**Windows:**
```batch
# PowerShell
.\scripts\setup.ps1

# Command Prompt
scripts\setup.bat
```

**Manual Setup:**
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python main.py
```

### Start Development Server
```bash
# With auto-reload (development)
python main.py --mode dev

# Or using uvicorn directly
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at: **http://127.0.0.1:8000**

---

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

### API Endpoints

#### 1. Root Information
```
GET /
```
Returns API information, version, and available endpoints.

#### 2. Assessment Lookup
```
GET /api/v1/assessments/lookup?address={address}
```
Single address lookup with exact matching.

**Parameters:**
- `address` (string, required): Full address to search

**Example:**
```bash
curl "http://127.0.0.1:8000/api/v1/assessments/lookup?address=1366%20Kings%20Avenue,%20West%20Vancouver"
```

**Response:**
```json
{
  "address": "1366 Kings Avenue, West Vancouver",
  "assessment_value": 2000000.0,
  "found": true,
  "search_type": "exact",
  "execution_time_ms": 2.5,
  "cached": false
}
```

#### 3. Bulk Lookup
```
POST /api/v1/assessments/bulk-lookup
```
Multiple address lookups in a single request.

**Request Body:**
```json
{
  "addresses": [
    "1366 Kings Avenue, West Vancouver",
    "1234 Example Street, Vancouver"
  ],
  "fuzzy_search": false
}
```

#### 4. Fuzzy Search
```
GET /api/v1/assessments/fuzzy-search?query={query}&limit={limit}&min_score={min_score}
```
Fuzzy matching for partial or misspelled addresses.

**Parameters:**
- `query` (string, required): Search query
- `limit` (integer, optional): Maximum results (default: 10)
- `min_score` (float, optional): Minimum similarity score (default: 0.6)

#### 5. Statistics
```
GET /api/v1/assessments/statistics
```
Dataset statistics and insights.

**Response:**
```json
{
  "total_records": 10,
  "value_stats": {
    "min": 800000.0,
    "max": 2000000.0,
    "mean": 1345000.0,
    "median": 1350000.0
  },
  "data_freshness": {
    "last_updated": "2025-10-03T04:29:32Z",
    "cache_size": 156,
    "cache_hit_rate": 0.75
  }
}
```

#### 6. Health Check
```
GET /health
```
Service health and status information.

---

## 🧪 Testing & Development

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test categories
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m slow          # Performance tests
```

### Development Workflow
```bash
# 1. Activate environment
venv\Scripts\activate    # Windows
source venv/bin/activate # macOS/Linux

# 2. Start development server
python main.py --mode dev

# 3. Make changes (server auto-reloads)

# 4. Run tests
pytest

# 5. Check coverage
pytest --cov=app --cov-report=term-missing
```

### Project Structure
```
bc-lookup-api/
├── app/                    # Application package
│   ├── api/               # API routes and endpoints
│   ├── core/              # Core functionality (config, logging, exceptions)
│   ├── models/            # Pydantic models and schemas
│   ├── services/          # Business logic and data services
│   └── main.py            # FastAPI application setup
├── tests/                 # Test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── performance/       # Performance tests
├── data/                  # Sample data files
├── docs/                  # Additional documentation
├── scripts/               # Utility scripts
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
└── pytest.ini            # Test configuration
```

---

## 📊 Sample Data

The API includes sample BC Assessment data for testing:

```csv
address,assessment_value
1366 Kings Avenue, West Vancouver,2000000
1234 Example Street, Vancouver,1500000
5678 Demo Road, Burnaby,1200000
910 Sample Ave, Richmond,1350000
1111 Test Street, Surrey,950000
```

**Test these addresses:**
- `1366 Kings Avenue, West Vancouver` ($2,000,000)
- `1234 Example Street, Vancouver` ($1,500,000)
- `5678 Demo Road, Burnaby` ($1,200,000)

---

## 🔧 Configuration

### Environment Variables
```bash
# Application
ENVIRONMENT=development
PROJECT_NAME=bc-lookup-api

# API Configuration  
API_HOST=127.0.0.1
API_PORT=8000
API_DEBUG=true

# Data Configuration
DATA_CSV_FILE_PATH=data/assessments.csv
DATA_CACHE_ENABLED=true
DATA_CACHE_TTL_MINUTES=60
DATA_CACHE_MAX_SIZE=1000

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Configuration Files
- `app/core/config.py` - Main configuration management
- `pytest.ini` - Test runner configuration
- `requirements.txt` - Python dependencies

---

## 🚦 Error Handling

The API provides comprehensive error responses:

### Validation Errors (422)
```json
{
  "error": "Validation failed",
  "details": [{
    "field": "address",
    "message": "Address cannot be empty",
    "type": "value_error"
  }],
  "request_id": "abc123"
}
```

### Not Found Errors (404)
```json
{
  "error": "Address not found",
  "message": "No assessment found for the provided address",
  "suggestions": [
    "1366 Kings Avenue, West Vancouver (similarity: 0.85)"
  ],
  "request_id": "abc123"
}
```

### Service Errors (503)
```json
{
  "error": "Service temporarily unavailable",
  "message": "Assessment data is currently being updated",
  "retry_after": 30,
  "request_id": "abc123"
}
```

---

## 🔍 Performance & Monitoring

### Metrics Available
- **Response times**: Per-endpoint performance tracking
- **Cache statistics**: Hit rates and cache efficiency
- **Error rates**: Success/failure ratios
- **Request volumes**: Traffic patterns and load analysis

### Performance Features
- **Smart caching**: LRU cache with configurable TTL
- **Fuzzy matching**: Optimized string similarity algorithms
- **Bulk operations**: Efficient batch processing
- **Connection pooling**: Optimized resource management

---

## 🛠️ Troubleshooting

### Common Issues

**1. Port already in use**
```bash
# Find process using port 8000
netstat -ano | findstr :8000    # Windows
lsof -i :8000                   # macOS/Linux

# Kill the process or use different port
python main.py --port 8001
```

**2. Import errors**
```bash
# Ensure you're in the project root
cd bc-lookup-api

# Activate virtual environment
venv\Scripts\activate           # Windows
source venv/bin/activate        # macOS/Linux
```

**3. Missing dependencies**
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

### Debug Mode
Enable detailed logging and error traces:
```bash
python main.py --mode dev --debug
```

---

## 🚀 Production Deployment

### Production Server
```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn (Linux/macOS)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Or use the built-in production mode
python main.py --mode prod --host 0.0.0.0 --port 8000
```

### Environment Setup
```bash
# Set production environment
export ENVIRONMENT=production
export API_DEBUG=false
export LOG_LEVEL=WARNING
```

### Health Check Endpoint
Monitor service health at `/health` for:
- Service availability
- Data source connectivity  
- Cache performance
- Memory usage

---

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** changes (`git commit -m 'feat: add amazing feature'`)
4. **Push** to branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Commit Convention
This project follows [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New features
- `fix:` Bug fixes
- `test:` Adding tests
- `docs:` Documentation updates
- `refactor:` Code refactoring

---

## 🙋‍♂️ Support

- **Documentation**: http://127.0.0.1:8000/docs
- **Issues**: Create an issue on GitHub
- **Discussions**: Use GitHub Discussions for questions

---

**Built with ❤️ using FastAPI and modern Python practices**
