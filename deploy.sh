#!/bin/bash
# MindEase Deployment Script

set -e

echo "🚀 MindEase Deployment Script"
echo "============================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️ $1${NC}"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_status "Docker and Docker Compose are installed"
}

# Setup environment file
setup_env() {
    if [ ! -f .env ]; then
        print_info "Creating .env file from template..."
        cp .env.example .env
        print_status ".env file created"
        print_warning "Please edit .env file with your preferred settings"
        print_info "Key settings to review:"
        echo "  - SECRET_KEY (change from default)"
        echo "  - OLLAMA_MODEL (choose your preferred AI model)"
        echo "  - Ports (if you need different ports)"
        echo ""
        read -p "Do you want to edit .env now? (y/n): " edit_env
        if [[ $edit_env =~ ^[Yy]$ ]]; then
            ${EDITOR:-nano} .env
        fi
    else
        print_status ".env file already exists"
    fi
}

# Check system resources
check_resources() {
    print_info "Checking system resources..."
    
    # Check memory
    total_mem=$(free -g | awk '/^Mem:/{print $2}')
    if [ "$total_mem" -lt 4 ]; then
        print_warning "Low memory detected (${total_mem}GB). Consider using a lightweight model."
        print_info "Recommended: Set OLLAMA_MODEL=gemma in .env"
    else
        print_status "Memory looks good (${total_mem}GB)"
    fi
    
    # Check disk space
    available_space=$(df . | awk 'NR==2{printf "%.0f", $4/1024/1024}')
    if [ "$available_space" -lt 10 ]; then
        print_warning "Low disk space detected (${available_space}GB). AI models require significant space."
    else
        print_status "Disk space looks good (${available_space}GB available)"
    fi
}

# Deploy the application
deploy() {
    print_info "Starting MindEase deployment..."
    
    # Build and start services
    print_info "Building and starting services..."
    docker-compose up -d --build
    
    print_status "Services started!"
    
    # Wait for services to be ready
    print_info "Waiting for services to be ready..."
    sleep 10
    
    # Check service status
    if docker-compose ps | grep -q "Up"; then
        print_status "Services are running"
    else
        print_error "Some services failed to start"
        print_info "Check logs with: docker-compose logs"
        exit 1
    fi
}

# Check deployment health
check_health() {
    print_info "Checking deployment health..."
    
    # Wait for application to be ready
    max_attempts=30
    attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -f http://localhost:8000/health >/dev/null 2>&1; then
            print_status "Backend is healthy!"
            break
        else
            echo -n "."
            sleep 2
            ((attempt++))
        fi
    done
    
    if [ $attempt -eq $max_attempts ]; then
        print_error "Backend health check failed"
        return 1
    fi
    
    # Check frontend
    if curl -f http://localhost:3000 >/dev/null 2>&1; then
        print_status "Frontend is accessible!"
    else
        print_warning "Frontend may not be ready yet"
    fi
    
    # Check Ollama
    if curl -f http://localhost:11434/api/tags >/dev/null 2>&1; then
        print_status "Ollama is running!"
    else
        print_warning "Ollama may still be starting up"
    fi
}

# Show deployment information
show_info() {
    echo ""
    echo "🎉 MindEase Deployment Complete!"
    echo "================================"
    echo ""
    echo "📱 Frontend:    http://localhost:3000"
    echo "🔧 API Docs:    http://localhost:8000/docs"
    echo "❤️ Health:      http://localhost:8000/health"
    echo "🤖 Ollama:      http://localhost:11434"
    echo ""
    echo "📊 Useful Commands:"
    echo "  View logs:           docker-compose logs -f"
    echo "  Check status:        docker-compose ps"
    echo "  Stop services:       docker-compose down"
    echo "  Restart services:    docker-compose restart"
    echo "  Update deployment:   ./deploy.sh update"
    echo ""
    echo "🔍 Troubleshooting:"
    echo "  Backend logs:        docker-compose logs mindease-app"
    echo "  Ollama logs:         docker-compose logs ollama"
    echo "  Model status:        docker-compose exec ollama ollama list"
    echo ""
}

# Update deployment
update_deployment() {
    print_info "Updating MindEase deployment..."
    
    # Pull latest changes (if git repo)
    if [ -d ".git" ]; then
        print_info "Pulling latest code..."
        git pull origin main
    fi
    
    # Rebuild and restart
    print_info "Rebuilding services..."
    docker-compose down
    docker-compose up -d --build
    
    print_status "Update complete!"
}

# Main script logic
main() {
    case "${1:-deploy}" in
        "deploy")
            check_docker
            setup_env
            check_resources
            deploy
            check_health
            show_info
            ;;
        "update")
            check_docker
            update_deployment
            check_health
            show_info
            ;;
        "stop")
            print_info "Stopping MindEase services..."
            docker-compose down
            print_status "Services stopped"
            ;;
        "start")
            print_info "Starting MindEase services..."
            docker-compose up -d
            check_health
            show_info
            ;;
        "logs")
            docker-compose logs -f
            ;;
        "status")
            docker-compose ps
            echo ""
            check_health
            ;;
        "help")
            echo "MindEase Deployment Script"
            echo ""
            echo "Usage: $0 [command]"
            echo ""
            echo "Commands:"
            echo "  deploy    Deploy MindEase (default)"
            echo "  update    Update existing deployment"
            echo "  start     Start services"
            echo "  stop      Stop services"
            echo "  logs      View logs"
            echo "  status    Check service status"
            echo "  help      Show this help"
            echo ""
            ;;
        *)
            print_error "Unknown command: $1"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
