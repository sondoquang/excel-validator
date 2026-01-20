#!/bin/bash

echo "=========================================="
echo "Excel Validator App - Setup Script"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.11 or higher.${NC}"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}Node.js is not installed. Please install Node.js 18 or higher.${NC}"
    exit 1
fi

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}PostgreSQL is not installed. Please install PostgreSQL 15 or higher.${NC}"
fi

# Check if Redis is installed
if ! command -v redis-cli &> /dev/null; then
    echo -e "${YELLOW}Redis is not installed. Please install Redis 7 or higher.${NC}"
fi

echo -e "${GREEN}✓ Prerequisites check completed${NC}"
echo ""

# Setup Backend
echo "Setting up Backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=excel_validator
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

MAX_EXCEL_ROWS=100000
MAX_FILE_SIZE=52428800
VALIDATION_TIMEOUT=300
EOF
fi

# Create database
echo "Setting up database..."
echo "Please ensure PostgreSQL is running and create database 'excel_validator' if it doesn't exist."
echo "You can do this by running: createdb excel_validator"
read -p "Press Enter to continue..."

# Run migrations
echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo "Creating superuser..."
python manage.py createsuperuser

cd ..

echo -e "${GREEN}✓ Backend setup completed${NC}"
echo ""

# Setup Frontend
echo "Setting up Frontend..."
cd frontend

# Install dependencies
echo "Installing Node.js dependencies..."
npm install

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
VITE_API_URL=http://localhost:8000/api
EOF
fi

cd ..

echo -e "${GREEN}✓ Frontend setup completed${NC}"
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p backend/media/uploads
mkdir -p backend/staticfiles

echo -e "${GREEN}✓ Directories created${NC}"
echo ""

echo "=========================================="
echo -e "${GREEN}Setup completed successfully!${NC}"
echo "=========================================="
echo ""
echo "To start the application:"
echo ""
echo "1. Start PostgreSQL and Redis:"
echo "   - PostgreSQL: pg_ctl -D /usr/local/var/postgres start"
echo "   - Redis: redis-server"
echo ""
echo "2. Start Backend (in separate terminals):"
echo "   Terminal 1: cd backend && source venv/bin/activate && python manage.py runserver"
echo "   Terminal 2: cd backend && source venv/bin/activate && celery -A config worker -l info"
echo "   Terminal 3: cd backend && source venv/bin/activate && celery -A config beat -l info"
echo ""
echo "3. Start Frontend:"
echo "   cd frontend && npm run dev"
echo ""
echo "4. Access the application:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000/api"
echo "   - Admin Panel: http://localhost:8000/admin"
echo ""
echo -e "${GREEN}Happy coding!${NC}"
