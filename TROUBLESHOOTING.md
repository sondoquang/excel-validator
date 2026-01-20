# 🔧 Installation Troubleshooting Guide

## Common Installation Issues & Solutions

### Issue 1: Django Version Conflicts

**Error:**
```
ERROR: Cannot install Django==5.0.1 and django-celery-beat 2.5.0 because these package versions have conflicting dependencies.
```

**Solution:**
We've fixed this! The requirements.txt now uses Django 4.2 LTS which is compatible with all packages.

```bash
# Use the updated requirements.txt
pip install -r requirements.txt

# OR use minimal requirements for faster installation
pip install -r requirements-minimal.txt
```

---

### Issue 2: psycopg2-binary Installation Fails

**Error:**
```
ERROR: Failed building wheel for psycopg2-binary
```

**Solution (Linux/Ubuntu):**
```bash
sudo apt-get update
sudo apt-get install python3-dev libpq-dev
pip install psycopg2-binary
```

**Solution (macOS):**
```bash
brew install postgresql
pip install psycopg2-binary
```

**Solution (Windows):**
```bash
# Download pre-built binary
pip install psycopg2-binary --only-binary :all:
```

---

### Issue 3: Pandas Installation Takes Too Long

**Solution:**
```bash
# Use pre-built wheels
pip install --only-binary :all: pandas

# OR install minimal requirements first
pip install -r requirements-minimal.txt
```

---

### Issue 4: python-magic Installation Issues

**Error:**
```
ERROR: Could not find a version that satisfies the requirement python-magic
```

**Solution:**

**On Linux:**
```bash
sudo apt-get install libmagic1
pip install python-magic
```

**On macOS:**
```bash
brew install libmagic
pip install python-magic
```

**On Windows:**
```bash
# Use python-magic-bin instead
pip install python-magic-bin
```

Then update imports in your code:
```python
# Change this in files/models.py if needed
try:
    import magic
except ImportError:
    # Windows alternative
    import magic
```

---

### Issue 5: Virtual Environment Not Activating

**Windows:**
```bash
# If you get execution policy error
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate
venv\Scripts\activate
```

**Linux/macOS:**
```bash
# Make sure you're using correct Python
python3 -m venv venv
source venv/bin/activate
```

---

### Issue 6: Redis Connection Error

**Error:**
```
redis.exceptions.ConnectionError: Error 111 connecting to localhost:6379
```

**Solution:**

**Ubuntu/Debian:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

**macOS:**
```bash
brew install redis
brew services start redis
```

**Windows:**
```bash
# Download Redis from: https://github.com/microsoftarchive/redis/releases
# Or use Docker:
docker run -d -p 6379:6379 redis:alpine
```

**Test Redis:**
```bash
redis-cli ping
# Should return: PONG
```

---

### Issue 7: PostgreSQL Database Creation Fails

**Solution:**

**Check PostgreSQL is running:**
```bash
# Linux
sudo systemctl status postgresql

# macOS
brew services list | grep postgresql

# Start if not running
brew services start postgresql@15  # macOS
sudo systemctl start postgresql    # Linux
```

**Create database manually:**
```bash
# Method 1: Using createdb
createdb excel_validator

# Method 2: Using psql
psql -U postgres
CREATE DATABASE excel_validator;
\q
```

**If you get authentication errors:**
```bash
# Edit pg_hba.conf
sudo nano /etc/postgresql/15/main/pg_hba.conf

# Change this line:
# local   all   all   peer
# TO:
# local   all   all   md5

# Restart PostgreSQL
sudo systemctl restart postgresql
```

---

### Issue 8: Migrations Fail

**Error:**
```
django.db.utils.OperationalError: could not connect to server
```

**Solution:**

1. **Check database settings in .env:**
```bash
DB_NAME=excel_validator
DB_USER=postgres
DB_PASSWORD=postgres  # Use your actual password
DB_HOST=localhost
DB_PORT=5432
```

2. **Test database connection:**
```bash
psql -U postgres -h localhost -d excel_validator
```

3. **Run migrations again:**
```bash
python manage.py migrate --run-syncdb
```

---

### Issue 9: Node.js/npm Issues (Frontend)

**Error:**
```
npm ERR! code ENOENT
```

**Solution:**

**Update Node.js:**
```bash
# Check version (need 18+)
node --version

# Update using nvm (recommended)
nvm install 18
nvm use 18

# Or download from: https://nodejs.org/
```

**Clear npm cache:**
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

---

### Issue 10: Celery Worker Won't Start

**Error:**
```
ImportError: cannot import name 'Celery' from 'celery'
```

**Solution:**

```bash
# Reinstall celery
pip uninstall celery
pip install celery==5.3.6

# Make sure Redis is running
redis-cli ping

# Start worker with verbose logging
celery -A config worker -l debug
```

---

## Quick Fixes Checklist

Before asking for help, try these:

- [ ] **Activate virtual environment**: `source venv/bin/activate`
- [ ] **Update pip**: `pip install --upgrade pip`
- [ ] **Check Python version**: `python --version` (need 3.11+)
- [ ] **Check PostgreSQL**: `psql --version` and service running
- [ ] **Check Redis**: `redis-cli ping`
- [ ] **Clear Python cache**: `find . -type d -name __pycache__ -exec rm -rf {} +`
- [ ] **Reinstall requirements**: `pip install -r requirements.txt --force-reinstall`

---

## Alternative: Use Docker (Easiest!)

If you're having too many issues with manual installation, use Docker:

```bash
# Install Docker Desktop
# Then run:
docker-compose up -d

# All dependencies are handled automatically!
```

---

## Minimal Installation (Skip Optional Packages)

If full requirements.txt is problematic, use minimal version:

```bash
# Install only core packages
pip install -r requirements-minimal.txt

# This skips:
# - pandera (advanced validation)
# - pydantic (optional)
# - email-validator (optional)
# - AWS S3 support (optional)
# - Testing libraries (optional)
```

---

## Getting Help

If issues persist:

1. **Check Python version**: Must be 3.11 or higher
2. **Check logs**: Look at terminal output for specific errors
3. **Search error message**: Copy exact error to Google
4. **Check Django version**: Should be 4.2.11
5. **Use Docker**: Avoids most dependency issues

---

## Platform-Specific Quick Start

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv python3-pip
sudo apt-get install postgresql postgresql-contrib
sudo apt-get install redis-server libpq-dev
```

### macOS
```bash
brew install python@3.11
brew install postgresql@15
brew install redis
brew services start postgresql@15
brew services start redis
```

### Windows
```bash
# Download and install:
# - Python 3.11+ from python.org
# - PostgreSQL from postgresql.org
# - Redis from github.com/microsoftarchive/redis

# OR use WSL2 (Windows Subsystem for Linux):
wsl --install
# Then follow Ubuntu instructions
```

---

## Success Checklist

Your installation is successful when:

- ✅ Virtual environment activated
- ✅ `pip list` shows Django 4.2.11
- ✅ PostgreSQL running and database created
- ✅ Redis running (`redis-cli ping` works)
- ✅ `python manage.py migrate` completes without errors
- ✅ `python manage.py runserver` starts server
- ✅ Can visit http://localhost:8000

---

**Still having issues?** 
- Check the main README.md for detailed setup instructions
- Review QUICKSTART.md for step-by-step guide
- Consider using Docker for hassle-free setup
