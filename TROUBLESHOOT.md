# 🔧 LifeFlow Troubleshooting Guide

## ⚠️ When Website Isn't Working

### 🚨 Common Issues & Solutions

#### 1. **Port Already in Use**
**Error:** `Address already in use`
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process
taskkill /PID <PID> /F

# Or use different port
python app.py --port 5001
```

#### 2. **Missing Dependencies**
**Error:** `ModuleNotFoundError: No module named 'flask'`
```bash
# Install Flask
pip install flask flask-sqlalchemy werkzeug

# Install all required packages
pip install flask flask-sqlalchemy werkzeug python-dotenv
```

#### 3. **Database Issues**
**Error:** `OperationalError: database is locked`
```bash
# Delete database file and recreate
del blood_donation.db

# Recreate database
python -c "from app import db, app; app.app_context().push(); db.create_all()"
```

#### 4. **Python Version Issues**
**Error:** Python version incompatibility
```bash
# Check Python version
python --version

# Should be 3.7 or higher
# If not, install Python 3.8+
```

### 🛠️ Quick Fix Steps

#### Step 1: Clean Environment
```bash
# Navigate to project folder
cd "c:/Users/HP ZBOOK I7-9TH/OneDrive/Desktop/blood"

# Delete cache files
del /s /q __pycache__
del /s /q *.pyc
del blood_donation.db
```

#### Step 2: Install Dependencies
```bash
# Install required packages
pip install flask flask-sqlalchemy werkzeug

# Verify installation
pip list | findstr flask
```

#### Step 3: Initialize Database
```bash
# Create fresh database
python -c "from app import db, app; app.app_context().push(); db.create_all()"
```

#### Step 4: Start Server
```bash
# Start Flask app
python app.py
```

### 🔍 Alternative Methods

#### Method 1: Use Command Prompt
1. Open **Command Prompt** (not PowerShell)
2. Navigate: `cd "c:/Users/HP ZBOOK I7-9TH/OneDrive/Desktop/blood"`
3. Run: `python app.py`

#### Method 2: Use Python IDLE
1. Open Python IDLE
2. File → Open → `app.py`
3. Press F5 to run

#### Method 3: Use VS Code
1. Open VS Code
2. Open `blood` folder
3. Press `Ctrl+F5` to run

### 📱 Test Different Ports

If port 5000 doesn't work, try:
- `http://127.0.0.1:5001`
- `http://localhost:5000`
- `http://localhost:5001`

### 🚀 Manual Server Start

#### Option 1: Direct Python
```python
# Create test_server.py
from app import app
app.run(host='127.0.0.1', port=5000, debug=True)
```

#### Option 2: Use Flask CLI
```bash
# Set Flask app
set FLASK_APP=app.py

# Run Flask
flask run
```

### 📋 Debug Checklist

- [ ] Python 3.7+ installed
- [ ] Flask installed
- [ ] In correct directory
- [ ] Database created
- [ ] Port 5000 available
- [ ] No syntax errors in app.py
- [ ] Templates folder exists
- [ ] Static folder exists

### 🔧 If Still Not Working

#### Create Simple Test Server
```python
# test_server.py
from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return "LifeFlow is Working!"

if __name__ == '__main__':
    app.run(debug=True)
```

Run: `python test_server.py`
Visit: `http://127.0.0.1:5000`

### 📞 Get Help

1. **Check error messages** - Copy full error text
2. **Verify file structure** - All files in correct folders
3. **Test with minimal server** - Use test_server.py above
4. **Restart computer** - Sometimes fixes port issues

---

## 🎯 Quick Fix Commands

**Copy and paste these commands:**
```bash
cd "c:/Users/HP ZBOOK I7-9TH/OneDrive/Desktop/blood"
del blood_donation.db
pip install flask flask-sqlalchemy
python -c "from app import db, app; app.app_context().push(); db.create_all()"
python app.py
```

**Then visit:** `http://127.0.0.1:5000`

**LifeFlow should be working! 🩸**
