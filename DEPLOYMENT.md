# Deployment Guide - Organizations Directory API

This guide provides detailed instructions for deploying the Organizations Directory API in various environments.

## 📋 Prerequisites

Before deploying, ensure you have:

- **Docker & Docker Compose** (v3.8+) for containerized deployment
- **PostgreSQL** (v12+) for database
- **Python** (v3.11+) for local deployment
- **Git** for code deployment

## 🐳 Docker Deployment (Recommended)

Docker deployment is the easiest and most reliable method.

### 1. Production Docker Deployment

#### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd test-api

# Copy environment template
cp .env.example .env
```

#### Step 2: Configure Environment Variables

Edit `.env` file for production:

```env
# Application settings
APP_NAME=Organizations Directory API
DEBUG=false
API_KEY=your-strong-production-api-key-here

# Database settings - use strong credentials
DATABASE_URL=postgresql://prod_user:strong_password@db:5432/organizations_db

# Server settings
HOST=0.0.0.0
PORT=8000

# Optional: Customize limits
MAX_SEARCH_RADIUS_KM=50.0
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

#### Step 3: Configure Docker Compose for Production

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: prod_user
      POSTGRES_PASSWORD: strong_password
      POSTGRES_DB: organizations_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backup:/backup  # For database backups
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U prod_user"]
      interval: 30s
      timeout: 10s
      retries: 3
    # Don't expose port in production (only internal access)

  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://prod_user:strong_password@db:5432/organizations_db
      API_KEY: your-strong-production-api-key-here
      DEBUG: false
      ENVIRONMENT: production
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  postgres_data:
    driver: local
```

#### Step 4: Deploy

```bash
# Build and start services
docker-compose -f docker-compose.prod.yml up -d --build

# Check status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f app
```

#### Step 5: Verify Deployment

```bash
# Test API health
curl http://localhost:8000/docs

# Test with API key
curl -H "X-API-Key: your-strong-production-api-key-here" \
     http://localhost:8000/organizations/
```

### 2. Development Docker Deployment

For development and testing:

```bash
# Use the default docker-compose.yml
docker-compose up --build

# The development setup includes:
# - Debug mode enabled
# - Auto-reload on code changes
# - Default API key: development-api-key
```

## 🖥️ Traditional Server Deployment

### 1. Ubuntu/Debian Server Deployment

#### Step 1: System Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3.11 python3.11-venv python3-pip postgresql postgresql-contrib nginx

# Create application user
sudo useradd -m -s /bin/bash orgs
sudo usermod -aG sudo orgs
```

#### Step 2: Database Setup

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE organizations_db;
CREATE USER orgs_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE organizations_db TO orgs_user;
\q

# Configure PostgreSQL for network connections
sudo nano /etc/postgresql/15/main/postgresql.conf
# Set: listen_addresses = 'localhost'

sudo nano /etc/postgresql/15/main/pg_hba.conf
# Add: local   organizations_db   orgs_user   md5

sudo systemctl restart postgresql
```

#### Step 3: Application Setup

```bash
# Switch to application user
sudo su - orgs

# Clone repository
git clone <your-repo-url> /home/orgs/app
cd /home/orgs/app

# Create Python virtual environment using conda
conda create -n orgs python=3.11
conda activate orgs

# Install dependencies
pip install -r requirements.txt
pip install gunicorn  # Production WSGI server

# Configure environment
cp .env.example .env
nano .env
```

Edit `.env`:
```env
APP_NAME=Organizations Directory API
DEBUG=false
API_KEY=your-production-api-key
DATABASE_URL=postgresql://orgs_user:secure_password@localhost:5432/organizations_db
HOST=127.0.0.1
PORT=8000
```

#### Step 4: Database Migration and Data

```bash
# Run migrations
alembic upgrade head

# Populate test data (optional)
python scripts/populate_data.py
```

#### Step 5: Systemd Service

Create `/etc/systemd/system/orgs-api.service`:

```ini
[Unit]
Description=Organizations Directory API
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=exec
User=orgs
Group=orgs
WorkingDirectory=/home/orgs/app
Environment=PATH=/home/orgs/miniconda3/envs/orgs/bin
ExecStart=/home/orgs/miniconda3/envs/orgs/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable orgs-api
sudo systemctl start orgs-api
sudo systemctl status orgs-api
```

#### Step 6: Nginx Reverse Proxy

Create `/etc/nginx/sites-available/orgs-api`:

```nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/orgs-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 2. CentOS/RHEL Deployment

Similar steps with package manager changes:

```bash
# Install packages
sudo dnf install -y python3.11 python3-pip postgresql-server postgresql-contrib nginx

# Initialize PostgreSQL
sudo postgresql-setup --initdb
sudo systemctl enable postgresql
sudo systemctl start postgresql
```

## ☸️ Kubernetes Deployment

### 1. Kubernetes Manifests

#### ConfigMap for Environment Variables

```yaml
# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: orgs-api-config
data:
  APP_NAME: "Organizations Directory API"
  DEBUG: "false"
  HOST: "0.0.0.0"
  PORT: "8000"
  MAX_SEARCH_RADIUS_KM: "50.0"
  DEFAULT_PAGE_SIZE: "20"
  MAX_PAGE_SIZE: "100"
```

#### Secret for Sensitive Data

```yaml
# k8s/secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: orgs-api-secrets
type: Opaque
stringData:
  API_KEY: "your-production-api-key"
  DATABASE_URL: "postgresql://user:password@postgres-service:5432/organizations_db"
```

#### Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orgs-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: orgs-api
  template:
    metadata:
      labels:
        app: orgs-api
    spec:
      containers:
      - name: orgs-api
        image: orgs-api:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: orgs-api-config
        - secretRef:
            name: orgs-api-secrets
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

#### Service

```yaml
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: orgs-api-service
spec:
  selector:
    app: orgs-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
```

#### Ingress

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: orgs-api-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: api.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: orgs-api-service
            port:
              number: 80
```

### 2. Deploy to Kubernetes

```bash
# Apply manifests
kubectl apply -f k8s/

# Check deployment
kubectl get pods
kubectl get services
kubectl logs -f deployment/orgs-api
```

## 🔧 Environment-Specific Configurations

### Development Environment

```env
DEBUG=true
API_KEY=development-api-key
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/organizations_db
MAX_SEARCH_RADIUS_KM=100.0
```

### Staging Environment

```env
DEBUG=false
API_KEY=staging-api-key-change-me
DATABASE_URL=postgresql://staging_user:staging_pass@staging-db:5432/organizations_db
MAX_SEARCH_RADIUS_KM=50.0
```

### Production Environment

```env
DEBUG=false
API_KEY=super-secure-production-key-32-chars-min
DATABASE_URL=postgresql://prod_user:very_secure_password@prod-db:5432/organizations_db
MAX_SEARCH_RADIUS_KM=25.0
DEFAULT_PAGE_SIZE=10
MAX_PAGE_SIZE=50
```

## 🔒 Security Considerations

### 1. API Key Security

- **Length**: Use API keys with at least 32 characters
- **Randomness**: Generate cryptographically secure random keys
- **Rotation**: Rotate API keys regularly
- **Storage**: Never commit API keys to version control

```bash
# Generate secure API key
openssl rand -hex 32
```

### 2. Database Security

- Use strong passwords (16+ characters)
- Enable SSL/TLS for database connections
- Restrict database network access
- Regular backups and backup encryption

### 3. Network Security

- Use HTTPS in production (with Let's Encrypt)
- Configure firewall rules
- Use VPC/private networks in cloud deployments
- Enable rate limiting

### 4. Application Security

- Set `DEBUG=false` in production
- Use environment variables for secrets
- Regular dependency updates
- Monitor for security vulnerabilities

## 📊 Monitoring and Logging

### 1. Health Checks

The application provides health check endpoints:

```bash
# Basic health check
curl http://localhost:8000/health

# Database health check
curl http://localhost:8000/health/db
```

### 2. Logging Configuration

Add to `.env`:

```env
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### 3. Monitoring with Prometheus

Add monitoring endpoints by installing:

```bash
pip install prometheus-fastapi-instrumentator
```

## 🔄 Database Backup and Restore

### 1. Automated Backups

```bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backup"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="organizations_db"

# Create backup
docker exec postgres_container pg_dump -U postgres $DB_NAME > $BACKUP_DIR/backup_$DATE.sql

# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.sql" -mtime +30 -delete
```

### 2. Restore from Backup

```bash
# Restore from backup
docker exec -i postgres_container psql -U postgres $DB_NAME < backup_20240115_120000.sql
```

## 🚀 Performance Optimization

### 1. Database Optimization

- Create indexes on frequently queried columns
- Configure PostgreSQL for your workload
- Use connection pooling

### 2. Application Optimization

- Increase Gunicorn workers for high load
- Use Redis for caching (if needed)
- Configure appropriate pagination limits

### 3. Infrastructure Optimization

- Use SSD storage for database
- Configure adequate RAM for database
- Use CDN for static assets (if any)

## 🐛 Troubleshooting

### Common Issues

#### 1. Database Connection Issues

```bash
# Check database connectivity
docker exec -it postgres_container psql -U postgres -d organizations_db

# Check connection string format
echo $DATABASE_URL
```

#### 2. Migration Issues

```bash
# Check migration status
alembic current

# Reset to clean state (CAUTION: DESTROYS DATA)
alembic downgrade base
alembic upgrade head
```

#### 3. Docker Issues

```bash
# Restart services
docker-compose down
docker-compose up --build

# Check logs
docker-compose logs app
docker-compose logs db
```

#### 4. Permission Issues

```bash
# Fix file permissions
sudo chown -R orgs:orgs /home/orgs/app
sudo chmod +x /home/orgs/app/scripts/*
```

### Log Analysis

```bash
# View application logs
sudo journalctl -u orgs-api -f

# View nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# View PostgreSQL logs
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

## 📞 Support

For deployment issues:

1. Check the troubleshooting section above
2. Verify all environment variables are set correctly
3. Check service logs for error messages
4. Ensure all dependencies are installed
5. Verify network connectivity and firewall settings

For production deployments, consider:
- Load balancing with multiple instances
- Database clustering for high availability
- Geographic distribution for global access
- Professional monitoring solutions 