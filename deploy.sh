#!/bin/bash

# LifeFlow Blood Donation Platform - Deployment Script
# This script automates the deployment process for both web and mobile versions

set -e

echo "🩸 LifeFlow Blood Donation Platform - Deployment Script"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}[HEADER]${NC} $1"
}

# Check if required tools are installed
check_dependencies() {
    print_header "Checking dependencies..."
    
    # Check Python
    if command -v python3 &> /dev/null; then
        print_status "Python3 is installed"
    else
        print_error "Python3 is not installed. Please install Python 3.8+"
        exit 1
    fi
    
    # Check Node.js (for mobile)
    if command -v node &> /dev/null; then
        print_status "Node.js is installed"
    else
        print_warning "Node.js is not installed. Mobile app deployment will be skipped."
    fi
    
    # Check Docker
    if command -v docker &> /dev/null; then
        print_status "Docker is installed"
    else
        print_warning "Docker is not installed. Docker deployment will be skipped."
    fi
    
    # Check Git
    if command -v git &> /dev/null; then
        print_status "Git is installed"
    else
        print_warning "Git is not installed."
    fi
}

# Web deployment
deploy_web() {
    print_header "Deploying Web Application..."
    
    # Install Python dependencies
    print_status "Installing Python dependencies..."
    pip3 install -r requirements.txt
    
    # Create instance directory if it doesn't exist
    mkdir -p instance
    
    # Set environment variables
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from template..."
        cp .env.example .env
        print_warning "Please edit .env file with your configuration before running in production."
    fi
    
    # Run database migrations
    print_status "Initializing database..."
    python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
    
    print_status "Web application deployment completed!"
    print_status "Run 'python3 app.py' to start the web server"
}

# Docker deployment
deploy_docker() {
    print_header "Deploying with Docker..."
    
    if command -v docker-compose &> /dev/null; then
        print_status "Building and starting Docker containers..."
        docker-compose up -d --build
        print_status "Docker deployment completed!"
        print_status "Web application is running on http://localhost"
    else
        print_error "Docker Compose is not installed. Please install Docker Compose."
        exit 1
    fi
}

# Mobile app setup
setup_mobile() {
    print_header "Setting up Mobile Application..."
    
    if command -v node &> /dev/null; then
        cd mobile
        
        # Install Node.js dependencies
        print_status "Installing Node.js dependencies..."
        npm install
        
        # Check if Expo CLI is installed
        if ! command -v expo &> /dev/null; then
            print_status "Installing Expo CLI..."
            npm install -g @expo/cli
        fi
        
        print_status "Mobile application setup completed!"
        print_status "Run 'cd mobile && npm start' to start the development server"
        print_status "Run 'cd mobile && expo build:android' to build for Android"
        print_status "Run 'cd mobile && expo build:ios' to build for iOS"
        
        cd ..
    else
        print_warning "Node.js is not installed. Skipping mobile app setup."
    fi
}

# Production deployment
deploy_production() {
    print_header "Production Deployment..."
    
    # Check if we're in production mode
    if [ "$1" = "--production" ]; then
        print_warning "Deploying to PRODUCTION environment"
        
        # Set production environment variables
        export FLASK_ENV=production
        
        # Use Gunicorn for production
        print_status "Starting production server with Gunicorn..."
        gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
    else
        print_warning "Use --production flag for production deployment"
        print_status "Current deployment is for development/testing"
    fi
}

# Create deployment package
create_package() {
    print_header "Creating deployment package..."
    
    # Create deployment directory
    mkdir -p deployment
    
    # Copy web application files
    cp -r app.py requirements.txt Dockerfile docker-compose.yml .env.example templates/ static/ deployment/
    
    # Copy mobile application files
    cp -r mobile/ deployment/
    
    # Create deployment scripts
    cat > deployment/deploy-web.sh << 'EOF'
#!/bin/bash
echo "Deploying LifeFlow Web Application..."
pip3 install -r requirements.txt
python3 app.py
EOF
    
    cat > deployment/deploy-mobile.sh << 'EOF'
#!/bin/bash
echo "Setting up LifeFlow Mobile Application..."
cd mobile
npm install
npm start
EOF
    
    # Create package
    tar -czf lifeflow-deployment.tar.gz deployment/
    
    print_status "Deployment package created: lifeflow-deployment.tar.gz"
}

# Health check
health_check() {
    print_header "Performing Health Check..."
    
    # Check if web server is running
    if curl -s http://localhost:5000 > /dev/null; then
        print_status "Web server is running and accessible"
    else
        print_warning "Web server is not running or not accessible"
    fi
    
    # Check database
    if [ -f "instance/blood_donation.db" ]; then
        print_status "Database file exists"
    else
        print_warning "Database file not found"
    fi
}

# Show usage
show_usage() {
    echo "Usage: $0 [OPTION]"
    echo ""
    echo "Options:"
    echo "  web              Deploy web application"
    echo "  docker            Deploy with Docker"
    echo "  mobile            Setup mobile application"
    echo "  production       Deploy to production (use with --production)"
    echo "  package          Create deployment package"
    echo "  health           Perform health check"
    echo "  all              Deploy everything (web + mobile)"
    echo "  help             Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 web                    # Deploy web application"
    echo "  $0 docker                  # Deploy with Docker"
    echo "  $0 mobile                  # Setup mobile app"
    echo "  $0 all                    # Deploy everything"
    echo "  $0 production --production  # Deploy to production"
}

# Main script logic
case "$1" in
    web)
        check_dependencies
        deploy_web
        ;;
    docker)
        check_dependencies
        deploy_docker
        ;;
    mobile)
        check_dependencies
        setup_mobile
        ;;
    production)
        check_dependencies
        deploy_production "$2"
        ;;
    package)
        create_package
        ;;
    health)
        health_check
        ;;
    all)
        check_dependencies
        deploy_web
        setup_mobile
        ;;
    help|--help|-h)
        show_usage
        ;;
    *)
        echo "Error: Invalid option"
        show_usage
        exit 1
        ;;
esac

print_status "Deployment script completed successfully! 🎉"
echo ""
echo "🩸 LifeFlow - Connecting Hearts, Saving Lives"
echo "📞 For support: support@lifeflow.com"
echo "🌐 Web: https://lifeflow.com"
