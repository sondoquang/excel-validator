# 🚀 Quick Start Guide - Excel Validator App

## Prerequisites Installation

### 1. Install Python 3.11+
```bash
# macOS (using Homebrew)
brew install python@3.11

# Ubuntu/Debian
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip

# Windows
# Download from https://www.python.org/downloads/
```

### 2. Install Node.js 18+
```bash
# macOS (using Homebrew)
brew install node

# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Windows
# Download from https://nodejs.org/
```

### 3. Install PostgreSQL 15+
```bash
# macOS (using Homebrew)
brew install postgresql@15
brew services start postgresql@15

# Ubuntu/Debian
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Windows
# Download from https://www.postgresql.org/download/windows/
```

### 4. Install Redis 7+
```bash
# macOS (using Homebrew)
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Windows
# Download from https://github.com/microsoftarchive/redis/releases
```

---

## 🎯 Fast Setup (5 minutes)

### Option 1: Automated Setup (Recommended)

```bash
# Clone or extract the project
cd excel-validator-app

# Run setup script
chmod +x setup.sh
./setup.sh

# Follow the prompts to:
# - Install dependencies
# - Create database
# - Run migrations
# - Create superuser
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd excel-validator-app/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create database
createdb excel_validator

# Create .env file
cat > .env << 'EOF'
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=excel_validator
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

CORS_ALLOWED_ORIGINS=http://localhost:3000
EOF

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

#### Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000/api" > .env
```

---

## 🏃 Running the Application

### Development Mode

Open **4 terminals** and run:

#### Terminal 1: Django Backend
```bash
cd backend
source venv/bin/activate
python manage.py runserver
```
✅ Backend running at: http://localhost:8000

#### Terminal 2: Celery Worker
```bash
cd backend
source venv/bin/activate
celery -A config worker -l info
```
✅ Celery worker processing async tasks

#### Terminal 3: Celery Beat (Optional - for scheduled tasks)
```bash
cd backend
source venv/bin/activate
celery -A config beat -l info
```

#### Terminal 4: React Frontend
```bash
cd frontend
npm run dev
```
✅ Frontend running at: http://localhost:3000

---

## 🎨 Accessing the Application

1. **Frontend (User Interface)**
   - URL: http://localhost:3000
   - Login with the superuser you created

2. **Backend API**
   - URL: http://localhost:8000/api
   - API Documentation: http://localhost:8000/api/docs (if configured)

3. **Django Admin Panel**
   - URL: http://localhost:8000/admin
   - Login with superuser credentials

---

## 🐳 Docker Setup (Alternative)

If you prefer Docker:

```bash
# Build and start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Admin: http://localhost:8000/admin

---

## 📝 First Steps After Setup

### 1. Login
- Go to http://localhost:3000
- Click "Login"
- Enter your superuser credentials

### 2. Upload Your First File
- Navigate to "Files" section
- Click "Upload File"
- Select an Excel or CSV file
- Wait for processing to complete

### 3. Create a Validation Schema
- Go to "Validation > Schemas"
- Click "Create Schema"
- Define rules for your columns:
  ```
  Example:
  - Column: email
    - Type: email
    - Required: Yes
    - Unique: Yes
  
  - Column: age
    - Type: integer
    - Range: min=0, max=150
  ```

### 4. Run Validation
- Go to "Validation > Results"
- Click "Run Validation"
- Select your uploaded file
- Select your validation schema
- Click "Start Validation"
- View results in real-time

### 5. Check for Duplicates
- Open any file
- Click "Check Duplicates"
- Select columns to check (e.g., email, phone)
- View duplicate groups

### 6. Transform Data
- Go to "Mapping > Templates"
- Create a mapping template
- Define column mappings and transformations
- Apply to your file
- Download transformed file

---

## 🔧 Troubleshooting

### Database Connection Error
```
Error: could not connect to server
```
**Fix:**
```bash
# Check if PostgreSQL is running
pg_ctl status

# Start PostgreSQL
pg_ctl -D /usr/local/var/postgres start  # macOS
sudo systemctl start postgresql          # Linux
```

### Redis Connection Error
```
Error: Error 111 connecting to localhost:6379
```
**Fix:**
```bash
# Check if Redis is running
redis-cli ping

# Start Redis
brew services start redis        # macOS
sudo systemctl start redis       # Linux
```

### Celery Not Processing Tasks
```
Fix: Make sure Celery worker is running in a separate terminal
```

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Or use different port
python manage.py runserver 8001
```

### Module Not Found
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 📚 Sample Data for Testing

### Sample Excel File Structure

Create a test file with these columns:

| Email | Name | Age | Phone | City |
|-------|------|-----|-------|------|
| john@example.com | John Doe | 30 | +1234567890 | New York |
| jane@example.com | Jane Smith | 25 | +0987654321 | London |
| john@example.com | John Doe | 30 | +1234567890 | New York |

This will help you test:
- Email validation
- Duplicate detection (row 1 and 3)
- Age range validation
- Phone format validation

---

## 🎓 Learning Resources

### Backend (Django)
- Django Documentation: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- Celery: https://docs.celeryproject.org/

### Frontend (React)
- React Documentation: https://react.dev/
- Tailwind CSS: https://tailwindcss.com/
- Zustand: https://github.com/pmndrs/zustand

### Data Processing
- Pandas: https://pandas.pydata.org/docs/
- OpenPyXL: https://openpyxl.readthedocs.io/

---

## 🤝 Getting Help

If you encounter issues:

1. Check the logs:
   - Backend: Terminal running Django
   - Celery: Terminal running Celery worker
   - Frontend: Terminal running Vite

2. Check the README.md for detailed documentation

3. Common issues and solutions are in the Troubleshooting section

---

## 🎉 You're All Set!

Your Excel Validator App is now running and ready to use!

**Next Steps:**
1. Upload some Excel files
2. Create validation schemas
3. Run validations and view results
4. Try duplicate detection
5. Transform data with mapping templates

**Happy validating!** 🚀

---

**Need more help?** Check the full README.md for comprehensive documentation.
