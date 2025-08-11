# 🐳 Docker Deployment Guide
## India Renewable Energy Forecasting Dashboard

This guide shows you how to run the renewable energy dashboard as a Docker container.

## 📋 Prerequisites

- Docker installed on your system
- Docker Compose (optional, for easier management)
- At least 2GB RAM available
- Internet connection (for data fetching)

## 🚀 Quick Start Methods

### Method 1: Using Docker Compose (Recommended)

This is the easiest way to run the dashboard:

```bash
# Navigate to project directory
cd /home/rochisnu/Run_code/project/Forecast

# Build and start the container
docker-compose up --build

# Or run in background (detached mode)
docker-compose up --build -d
```

**Access the dashboard:**
- Open your browser and go to: `http://localhost:8501`

**Stop the container:**
```bash
docker-compose down
```

### Method 2: Using Docker Commands

If you prefer using Docker directly:

```bash
# Navigate to project directory
cd /home/rochisnu/Run_code/project/Forecast

# Build the Docker image
docker build -t renewable-energy-dashboard .

# Run the container
docker run -p 8501:8501 \
  --name renewable-dashboard \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  renewable-energy-dashboard

# Or run in background
docker run -d -p 8501:8501 \
  --name renewable-dashboard \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  renewable-energy-dashboard
```

**Access the dashboard:**
- Open your browser and go to: `http://localhost:8501`

**Stop the container:**
```bash
docker stop renewable-dashboard
docker rm renewable-dashboard
```

## 🔧 Configuration Options

### Environment Variables

You can customize the dashboard behavior using environment variables:

```bash
# Custom port
docker run -p 8502:8502 \
  -e STREAMLIT_SERVER_PORT=8502 \
  renewable-energy-dashboard

# Disable usage stats
docker run -p 8501:8501 \
  -e STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
  renewable-energy-dashboard
```

### Volume Mounts

The Docker setup includes volume mounts for:
- `./data:/app/data` - Data persistence
- `./logs:/app/logs` - Log files

## 📊 Container Management

### View Running Containers
```bash
docker ps
```

### View Container Logs
```bash
# Using Docker Compose
docker-compose logs -f

# Using Docker directly
docker logs -f renewable-dashboard
```

### Restart Container
```bash
# Using Docker Compose
docker-compose restart

# Using Docker directly
docker restart renewable-dashboard
```

### Update Container
```bash
# Using Docker Compose
docker-compose down
docker-compose up --build -d

# Using Docker directly
docker stop renewable-dashboard
docker rm renewable-dashboard
docker build -t renewable-energy-dashboard .
docker run -d -p 8501:8501 --name renewable-dashboard renewable-energy-dashboard
```

## 🌐 Network Access

### Local Access
- Dashboard URL: `http://localhost:8501`
- Health Check: `http://localhost:8501/_stcore/health`

### Remote Access
If you want to access the dashboard from other machines:

```bash
# Allow external access (be careful with security)
docker run -p 0.0.0.0:8501:8501 renewable-energy-dashboard
```

Then access via: `http://YOUR_SERVER_IP:8501`

## 🔍 Troubleshooting

### Container Won't Start
```bash
# Check container logs
docker logs renewable-dashboard

# Check if port is already in use
netstat -tulpn | grep 8501

# Use different port
docker run -p 8502:8501 renewable-energy-dashboard
```

### Memory Issues
```bash
# Check container resource usage
docker stats renewable-dashboard

# Increase memory limit
docker run --memory=4g renewable-energy-dashboard
```

### Data Not Persisting
```bash
# Ensure volume mounts are correct
docker run -v $(pwd)/data:/app/data renewable-energy-dashboard

# Check volume permissions
ls -la data/ logs/
```

### Health Check Failing
```bash
# Check health status
docker inspect renewable-dashboard | grep Health -A 10

# Test health endpoint manually
curl http://localhost:8501/_stcore/health
```

## 🚀 Production Deployment

### Using Docker Compose for Production

Create a `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  renewable-energy-dashboard:
    build: .
    ports:
      - "80:8501"  # Use port 80 for production
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - STREAMLIT_SERVER_PORT=8501
      - STREAMLIT_SERVER_ADDRESS=0.0.0.0
      - STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Run with:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Behind a Reverse Proxy (Nginx)

If using Nginx as a reverse proxy:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📈 Performance Optimization

### Resource Limits
```bash
# Set CPU and memory limits
docker run --cpus="2" --memory="4g" renewable-energy-dashboard
```

### Multi-stage Build (Advanced)
For smaller image size, you can modify the Dockerfile to use multi-stage builds.

## 🔒 Security Considerations

1. **Don't expose to public internet** without proper authentication
2. **Use environment variables** for sensitive configuration
3. **Regular updates** of base images and dependencies
4. **Network isolation** using Docker networks
5. **Read-only filesystem** where possible

## 📝 Container Information

- **Base Image**: `python:3.9-slim`
- **Exposed Port**: `8501`
- **Working Directory**: `/app`
- **Health Check**: Enabled with 30s intervals
- **Restart Policy**: `unless-stopped`

## 🎯 Quick Commands Reference

```bash
# Build and run (one command)
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop everything
docker-compose down

# Rebuild after changes
docker-compose up --build --force-recreate -d

# Clean up everything
docker-compose down --volumes --rmi all
```

---

**🌱 Your renewable energy dashboard is now containerized and ready for deployment!**

For support or issues, check the container logs and ensure all requirements are met.
