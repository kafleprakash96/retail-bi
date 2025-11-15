#!/bin/bash
# Quick Setup Script for Retail Insights Platform

echo "🛍️  Retail Insights - Quick Setup Script"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install django pandas numpy matplotlib seaborn scikit-learn boto3 django-crontab reportlab

# Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p analytics/static/analytics/charts
mkdir -p media/uploads
mkdir -p analysis_logs

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the development server:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "Then visit: http://127.0.0.1:8000/"
echo ""
echo "Optional: Create a superuser for admin access"
echo "  python manage.py createsuperuser"
echo ""
