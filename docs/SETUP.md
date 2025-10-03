# Development Environment Setup Guide

This guide will help you set up the development environment for the BC Assessment Value Lookup API project.

## Prerequisites

### 1. Python Installation

You need Python 3.9+ installed on your system. If Python is not installed:

**For Windows:**
1. Download Python from https://python.org/downloads/
2. Run the installer and make sure to check "Add Python to PATH"
3. Verify installation by running: `python --version`

**Alternative - Using Microsoft Store:**
1. Run `python` in PowerShell and it will open Microsoft Store
2. Install Python from Microsoft Store

### 2. Git (Already installed)
✅ Git is already set up in this repository.

## Setup Steps

### 1. Create Virtual Environment
```powershell
# Navigate to project directory
cd "d:\Upwork\Jerome\bc-lookup-api"

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# If execution policy prevents activation, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2. Install Dependencies
```powershell
# Make sure virtual environment is activated
pip install -r requirements.txt
```

### 3. Verify Installation
```powershell
# Check installed packages
pip list

# Should show: fastapi, uvicorn, pandas, requests and their dependencies
```

### 4. Run the Application
```powershell
# Start the development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Alternative method
python main.py
```

### 5. Test the API
Open your browser and go to:
- API Documentation: http://127.0.0.1:8000/docs
- Alternative docs: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health
- Root endpoint: http://127.0.0.1:8000/

## Example API Calls

### Using curl (in PowerShell or Command Prompt):
```powershell
# Test root endpoint
curl "http://127.0.0.1:8000/"

# Test assessment lookup
curl "http://127.0.0.1:8000/assessment?address=1366%20Kings%20Avenue,%20West%20Vancouver"

# Test health endpoint
curl "http://127.0.0.1:8000/health"
```

### Using PowerShell Invoke-WebRequest:
```powershell
# Test root endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8000/" | Select-Object -ExpandProperty Content

# Test assessment lookup
Invoke-WebRequest -Uri "http://127.0.0.1:8000/assessment?address=1366%20Kings%20Avenue,%20West%20Vancouver" | Select-Object -ExpandProperty Content
```

## Project Structure

```
bc-lookup-api/
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── data/
│   └── assessments.csv  # Sample assessment data
├── scripts/             # Setup and utility scripts
│   ├── setup.bat       # Windows batch setup
│   ├── setup.ps1       # PowerShell setup
│   ├── start_server.bat # Start server (batch)
│   └── start_server.ps1 # Start server (PowerShell)
├── docs/
│   ├── SETUP.md        # This setup guide
│   └── DEV_ENV_READY.md # Development environment guide
├── venv/               # Virtual environment (created after setup)
└── README.md           # Project documentation
```

## Development Workflow

1. **Activate virtual environment** (every time you work on the project):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. **Start development server**:
   ```powershell
   uvicorn main:app --reload
   ```

3. **Make changes** to `main.py` and the server will automatically reload

4. **Test your changes** using the API documentation at http://127.0.0.1:8000/docs

5. **Deactivate virtual environment** when done:
   ```powershell
   deactivate
   ```

## Troubleshooting

### Python not found
- Make sure Python is installed and added to PATH
- Try using `py` instead of `python` if you have Python Launcher installed

### Virtual environment activation fails
- Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Or use Command Prompt instead: `venv\Scripts\activate.bat`

### Port already in use
- Change the port: `uvicorn main:app --reload --port 8001`
- Or kill the process using the port

### Dependencies installation fails
- Make sure virtual environment is activated
- Update pip: `python -m pip install --upgrade pip`
- Try installing packages one by one

## Next Steps

After setup is complete, you can:
1. Modify the CSV data in `assessments.csv`
2. Extend the API with new endpoints
3. Add database integration (PostgreSQL + PostGIS)
4. Implement Google Maps API geocoding
5. Add authentication and rate limiting