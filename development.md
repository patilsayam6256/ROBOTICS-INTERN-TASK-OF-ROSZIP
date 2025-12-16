# Deployment Guide

## Local Development

```bash
# 1. Clone repository
git clone https://github.com/yourusername/ros-code-checker.git
cd ros-code-checker

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run development server
export FLASK_ENV=development
python app.py

# 5. Open browser
# http://localhost:5000
```

## Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=app.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t ros-code-checker .
docker run -p 5000:5000 ros-code-checker
```

## Production Deployment (Ubuntu/Debian)

```bash
# 1. Install system dependencies
sudo apt-get update
sudo apt-get install python3-pip python3-venv git

# 2. Clone and setup
git clone https://github.com/yourusername/ros-code-checker.git
cd ros-code-checker
python3 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt
pip install gunicorn

# 4. Create systemd service
sudo nano /etc/systemd/system/ros-checker.service
```

Service file content:
```ini
[Unit]
Description=ROS Code Checker
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/home/user/ros-code-checker
Environment="PATH=/home/user/ros-code-checker/venv/bin"
ExecStart=/home/user/ros-code-checker/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ros-checker
sudo systemctl start ros-checker
```

## Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## AWS Deployment (EC2)

1. Launch EC2 instance (Ubuntu 20.04)
2. SSH into instance
3. Run production deployment steps above
4. Configure security groups for port 80/443
5. Install SSL certificate (Let's Encrypt)

## Performance Optimization

### Caching
```python
from flask_caching import Cache

cache = Cache(app, config={''CACHE_TYPE'': 'simple'})

@app.route('/api/status')
@cache.cached(timeout=60)
def status():
    ...
```

### Compression
```python
from flask_compress import Compress
Compress(app)
```

### Database Logging
- Consider adding SQLite for persistent logs
- Implement log rotation

## Monitoring

### Logging
```python
import logging
logging.basicConfig(filename='app.log', level=logging.INFO)
```

### Health Check
```python
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})
```

---

For questions, see README.md or create a GitHub issue.
