# MindEase Docker Deployment Guide

## Overview

This deployment configuration combines the MindEase backend and frontend into a single Docker image with Ollama integration for local AI processing.

## Architecture

```
┌─────────────────────────────────────────┐
│              Load Balancer              │
│                (Nginx)                  │
├─────────────────────────────────────────┤
│           MindEase Container            │
│  ┌─────────────┐    ┌─────────────────┐ │
│  │   Frontend  │    │     Backend     │ │
│  │   (React)   │    │   (FastAPI)     │ │
│  │   Port 80   │    │   Port 8000     │ │
│  └─────────────┘    └─────────────────┘ │
└─────────────────────────────────────────┘
              │
┌─────────────────────────────────────────┐
│           Ollama Container              │
│        (AI Models - LLM/TTS/STT)        │
│             Port 11434                  │
└─────────────────────────────────────────┘
```

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd MindEase

# Copy environment configuration
cp .env.example .env

# Edit .env with your preferences
nano .env
```

### 2. Deploy with Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Ollama API**: http://localhost:11434

## Configuration

### Environment Variables (.env)

The `.env` file controls all aspects of the deployment:

#### Essential Settings

```bash
# Ports
APP_PORT=3000                    # Frontend access port
API_PORT=8000                    # Backend API port
OLLAMA_PORT=11434               # Ollama service port

# AI Model Configuration
OLLAMA_MODEL=llama3.2           # Primary AI model
INIT_MODELS=llama3.2,mistral    # Models to download on startup

# Security
SECRET_KEY=your-unique-secret-key-here
```

#### Performance Tuning

```bash
# For low-resource systems
OLLAMA_MODEL=gemma              # Lightweight model (1.7GB)
STT_MODEL_SIZE=tiny             # Fast speech recognition
WORKERS=1                       # Single worker process

# For high-performance systems
OLLAMA_MODEL=llama3.1           # High-quality model (4.7GB)
STT_MODEL_SIZE=medium           # Better speech recognition
WORKERS=4                       # Multiple workers
OLLAMA_NUM_THREAD=8             # More CPU threads
```

## Deployment Options

### Development Deployment

```bash
# Development environment
NODE_ENV=development
DEBUG=true
LOG_LEVEL=DEBUG

docker-compose up -d
```

### Production Deployment

```bash
# Production environment
NODE_ENV=production
DEBUG=false
WORKERS=4
BACKEND_CORS_ORIGINS=https://yourdomain.com

docker-compose up -d
```

### GPU-Accelerated Deployment

```bash
# Enable GPU support in docker-compose.yml
# Uncomment the GPU sections and set:
OLLAMA_NUM_GPU=1
CUDA_VISIBLE_DEVICES=0

docker-compose up -d
```

## Service Management

### Container Operations

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart a specific service
docker-compose restart mindease-app

# View logs
docker-compose logs -f mindease-app
docker-compose logs -f ollama

# Execute commands in container
docker-compose exec mindease-app bash
docker-compose exec ollama ollama list
```

### Model Management

```bash
# List available models
docker-compose exec ollama ollama list

# Pull a new model
docker-compose exec ollama ollama pull llama3.1

# Remove a model
docker-compose exec ollama ollama rm llama3.1

# Test a model
docker-compose exec mindease-app python backend/advanced_ollama_manager.py test llama3.2
```

### Data Management

```bash
# Backup data
docker run --rm -v mindease_ollama_data:/source -v $(pwd):/backup alpine tar czf /backup/ollama_backup.tar.gz -C /source .
docker run --rm -v mindease_app_data:/source -v $(pwd):/backup alpine tar czf /backup/app_backup.tar.gz -C /source .

# Restore data
docker run --rm -v mindease_ollama_data:/target -v $(pwd):/backup alpine tar xzf /backup/ollama_backup.tar.gz -C /target
```

## Monitoring

### Health Checks

```bash
# Check application health
curl http://localhost:8000/health

# Check container health
docker-compose ps

# Detailed health information
docker inspect mindease-app | grep Health -A 10
```

### Performance Monitoring

```bash
# Resource usage
docker stats mindease-app ollama

# Container logs
docker-compose logs --tail=100 -f

# System resource usage
htop
nvidia-smi  # For GPU systems
```

### Log Analysis

```bash
# Application logs
docker-compose logs mindease-app | grep ERROR
docker-compose logs mindease-app | grep "response time"

# Nginx access logs
docker-compose exec mindease-app tail -f /var/log/nginx/access.log

# Backend application logs
docker-compose exec mindease-app tail -f /app/logs/mindease.log
```

## Troubleshooting

### Common Issues

#### Service Won't Start

```bash
# Check Docker daemon
systemctl status docker

# Check port conflicts
netstat -tlnp | grep :3000
netstat -tlnp | grep :8000
netstat -tlnp | grep :11434

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

#### Ollama Connection Issues

```bash
# Check Ollama status
docker-compose logs ollama

# Test Ollama API
curl http://localhost:11434/api/tags

# Restart Ollama
docker-compose restart ollama
```

#### AI Model Issues

```bash
# Re-download models
docker-compose exec ollama ollama pull llama3.2

# Clear model cache
docker volume rm mindease_ollama_data

# Check available models
docker-compose exec ollama ollama list
```

#### Performance Issues

```bash
# Check resource usage
docker stats

# Reduce model size
# Edit .env: OLLAMA_MODEL=gemma

# Increase timeout
# Edit .env: OLLAMA_TIMEOUT=120

# Restart with new settings
docker-compose down && docker-compose up -d
```

### Debug Mode

Enable comprehensive debugging:

```bash
# Edit .env
DEBUG=true
LOG_LEVEL=DEBUG
OLLAMA_DEBUG=true

# Restart services
docker-compose restart
```

## Scaling

### Horizontal Scaling

```bash
# Scale the main application
docker-compose up -d --scale mindease-app=3

# Use load balancer
# Configure nginx upstream with multiple backends
```

### Resource Scaling

```bash
# Increase worker processes
# Edit .env: WORKERS=4

# Increase Ollama parallel requests
# Edit .env: OLLAMA_NUM_PARALLEL=2

# Use more powerful models
# Edit .env: OLLAMA_MODEL=llama3.1
```

## Security

### Production Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Set specific CORS origins (not \*)
- [ ] Use HTTPS in production
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Implement rate limiting
- [ ] Use secrets management

### Security Configuration

```bash
# Production security settings
SECRET_KEY=your-complex-secret-key-here
BACKEND_CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Backup and Recovery

### Automated Backup

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/mindease"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup Ollama models
docker run --rm -v mindease_ollama_data:/source -v $BACKUP_DIR:/backup alpine \
  tar czf /backup/ollama_${DATE}.tar.gz -C /source .

# Backup application data
docker run --rm -v mindease_app_data:/source -v $BACKUP_DIR:/backup alpine \
  tar czf /backup/app_data_${DATE}.tar.gz -C /source .

echo "Backup completed: $BACKUP_DIR"
```

### Disaster Recovery

```bash
# Stop services
docker-compose down

# Restore volumes
docker volume create mindease_ollama_data
docker volume create mindease_app_data

# Restore data
docker run --rm -v mindease_ollama_data:/target -v /backups/mindease:/backup alpine \
  tar xzf /backup/ollama_YYYYMMDD_HHMMSS.tar.gz -C /target

# Restart services
docker-compose up -d
```

## Updates and Maintenance

### Application Updates

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Model Updates

```bash
# Update to newer models
docker-compose exec ollama ollama pull llama3.3

# Update configuration
# Edit .env: OLLAMA_MODEL=llama3.3

# Restart application
docker-compose restart mindease-app
```

### System Maintenance

```bash
# Clean up unused resources
docker system prune -f
docker volume prune -f

# Update base images
docker-compose pull
docker-compose build --no-cache
```

## Support

For additional help:

1. Check the [GitHub Issues](https://github.com/mindease/mindease/issues)
2. Review application logs
3. Join the community Discord
4. Contact support team

---

**Happy Deploying! 🚀**
