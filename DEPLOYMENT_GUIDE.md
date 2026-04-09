# Production Deployment Guide

**Last Updated**: April 9, 2026  
**Version**: 1.0.0  

---

## Table of Contents

1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Infrastructure Setup](#infrastructure-setup)
3. [Environment Configuration](#environment-configuration)
4. [Database Setup & Migration](#database-setup--migration)
5. [Deployment Strategies](#deployment-strategies)
6. [Scaling & Load Balancing](#scaling--load-balancing)
7. [Monitoring & Logging](#monitoring--logging)
8. [Security Hardening](#security-hardening)
9. [Rollback Procedures](#rollback-procedures)
10. [Support & Troubleshooting](#support--troubleshooting)

---

## Pre-Deployment Checklist

### Code Quality
- [ ] All tests passing (backend, frontend, integration)
- [ ] Code coverage > 80%
- [ ] No linting errors (Flake8, ESLint)
- [ ] Security scan completed (no critical vulns)
- [ ] Dependencies up-to-date
- [ ] All secrets removed from code

### Business
- [ ] Feature frozen for release
- [ ] Product acceptance sign-off
- [ ] Marketing/comms ready
- [ ] Support team trained
- [ ] Customer communication prepared

### Infrastructure
- [ ] Database backups verified
- [ ] Monitoring dashboards created
- [ ] Alert rules configured
- [ ] Load balancer configured
- [ ] CDN cache strategy defined

### Performance
- [ ] Load testing completed
- [ ] Database query optimized
- [ ] WebSocket connections tested (100+ concurrent)
- [ ] Image optimization verified
- [ ] API response time < 200ms
- [ ] WebSocket latency < 50ms

---

## Infrastructure Setup

### Cloud Provider Options

#### Option 1: AWS (Recommended for Scale)

**Services**:
- **ECS/EKS**: Container orchestration
- **RDS**: PostgreSQL managed database
- **ElastiCache**: Redis caching
- **ALB**: Application Load Balancer
- **CloudFront**: CDN for frontend
- **S3**: Static asset storage
- **CloudWatch**: Monitoring & logging
- **Route53**: DNS management

**Setup Script**:
```bash
# Create VPC and networking
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# Setup RDS PostgreSQL
aws rds create-db-instance \
  --db-instance-identifier signlan-prod \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --engine-version 15.2 \
  --master-username admin \
  --multi-az \
  --backup-retention-period 30

# Setup ElastiCache Redis
aws elasticache create-cache-cluster \
  --cache-cluster-id signlan-cache \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

#### Option 2: DigitalOcean (Budget-Friendly)

**Services**:
- **K8s**: Managed Kubernetes
- **Managed PostgreSQL**: Database
- **Managed Redis**: Cache
- **Load Balancer**: Ingress
- **Spaces**: Object storage
- **Monitor**: APM service

**Setup**:
```bash
# Create K8s cluster
doctl k8s cluster create signlan-prod \
  --region nyc3 \
  --count 3 \
  --machine-slug s-2vcpu-4gb

# Create managed database
doctl databases create postgresql signlan-db \
  --region nyc3 \
  --num-nodes 3
```

#### Option 3: Self-Hosted (Docker Swarm)

**Recommended Setup**:
- **3 Manager Nodes**: Cluster orchestration
- **5 Worker Nodes**: Application containers
- **3 Database Nodes**: PostgreSQL primary + replicas
- **2 Cache Nodes**: Redis cluster

---

## Environment Configuration

### Production Environment Variables

Create `.env.production`:

```bash
# Application
ENVIRONMENT=production
DEBUG=false
APP_NAME=Vaani-Verse
APP_VERSION=1.0.0

# Security
SECRET_KEY=<generate-with-secrets.token_hex(32)>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALLOWED_HOSTS=app.example.com,www.example.com
CORS_ORIGINS=https://example.com,https://www.example.com

# Database (RDS or self-hosted)
DATABASE_URL=postgresql+asyncpg://admin:${DB_PASSWORD}@signlan-db.xxxxx.us-east-1.rds.amazonaws.com:5432/signlan_prod
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_RECYCLE=3600
DATABASE_TIMEOUT=30

# Redis (ElastiCache or self-hosted)
REDIS_URL=redis://signlan-cache.xxxxx.cache.amazonaws.com:6379/0
REDIS_SSL=true
REDIS_TIMEOUT=10

# AWS/Storage
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=<from-iam-user>
AWS_SECRET_ACCESS_KEY=<from-iam-user>
S3_BUCKET=signlan-prod-assets
S3_URL=https://d111111abcdef8.cloudfront.net

# Monitoring
SENTRY_DSN=https://<key>@o1234567.ingest.sentry.io/1234567
NEW_RELIC_LICENSE_KEY=<key>
DATADOG_API_KEY=<key>

# Email (SendGrid)
SENDGRID_API_KEY=<key>
SENDER_EMAIL=noreply@example.com

# ML Model
ML_MODEL_PATH=/models/gesture_net.onnx
ML_LABEL_MAP_PATH=/models/label_map.json

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_DESTINATION=cloudwatch

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Session
SESSION_TIMEOUT_MINUTES=60
IDLE_TIMEOUT_MINUTES=30

# WebSocket
WS_HEARTBEAT_INTERVAL=30
WS_CONNECTION_TIMEOUT=300
```

### Docker Secrets Management

```bash
# Use Docker secrets (in Swarm mode)
echo "$DB_PASSWORD" | docker secret create db_password -
echo "$SECRET_KEY" | docker secret create app_secret_key -
echo "$JWT_SECRET" | docker secret create jwt_secret -

# Or use .env file with restricted permissions
chmod 600 .env.production
```

---

## Database Setup & Migration

### Initial Setup

```bash
# 1. Create database
createdb signlan_prod

# 2. Backup production database before migration
pg_dump -h db-host -U admin signlan_prod > backup_$(date +%Y%m%d_%H%M%S).sql

# 3. Run Alembic migrations
alembic upgrade head

# 4. Seed initial data
python seed_db.py --environment production --load-all

# 5. Verify integrity
psql -h db-host -U admin signlan_prod -c "SELECT COUNT(*) FROM users; SELECT COUNT(*) FROM lessons; SELECT COUNT(*) FROM gestures;"
```

### Connection Pooling (Production)

```python
# backend/app/core/database.py
from sqlalchemy.ext.asyncio import create_async_engine, pool

engine = create_async_engine(
    DATABASE_URL,
    poolclass=pool.NullPool,  # For serverless
    # OR
    poolclass=pool.QueuePool,  # For persistent connections
    pool_size=20,              # Number of connections
    max_overflow=10,           # Additional connections when pool exhausted
    pool_recycle=3600,         # Recycle connections after 1 hour
    pool_pre_ping=True,        # Verify connections before using
    echo_pool=False,           # Don't log pool messages
)
```

### Backup Strategy

```bash
#!/bin/bash
# backup_db.sh - Daily automated backup

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/backups/signlan

# Full backup every Sunday
if [ $(date +%u) -eq 0 ]; then
    pg_dump -h $DB_HOST -U $DB_USER $DB_NAME > $BACKUP_DIR/full_$TIMESTAMP.sql
else
    # Incremental backup other days
    pg_basebackup -h $DB_HOST -U $DB_USER -D $BACKUP_DIR/incremental_$TIMESTAMP
fi

# Compress backup
gzip $BACKUP_DIR/*_$TIMESTAMP.*

# Upload to S3
aws s3 cp $BACKUP_DIR/*_$TIMESTAMP.*.gz s3://$BACKUP_BUCKET/

# Prune old backups (keep 30 days)
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete
```

---

## Deployment Strategies

### Blue-Green Deployment

```yaml
# docker-compose-blue.yml (Running in production)
version: '3.8'
services:
  api-blue:
    image: signlan:1.0.0-blue
    ports:
      - "8001:8000"
    environment:
      - VERSION=1.0.0-blue

  web-blue:
    image: signlan-web:1.0.0-blue
    ports:
      - "3001:3000"
```

```yaml
# docker-compose-green.yml (New version staged)
version: '3.8'
services:
  api-green:
    image: signlan:1.0.1-green
    ports:
      - "8002:8000"
    environment:
      - VERSION=1.0.1-green

  web-green:
    image: signlan-web:1.0.1-green
    ports:
      - "3002:3000"
```

```bash
#!/bin/bash
# deploy_blue_green.sh

# 1. Start green environment
docker-compose -f docker-compose-green.yml up -d

# 2. Run smoke tests on green
sleep 10
if ! curl -f http://localhost:8002/api/v1/health; then
    echo "Green environment failed health check"
    docker-compose -f docker-compose-green.yml down
    exit 1
fi

# 3. Warm up caches
python scripts/warm_cache.py --host localhost:8002

# 4. Switch load balancer from blue to green
nginx_update_upstream green

# 5. Monitor for issues (5 minutes)
python scripts/monitor_health.py --duration 300 --host localhost:8002

# 6. Shutdown blue environment
docker-compose -f docker-compose-blue.yml down

echo "Deployment successful"
```

### Rolling Deployment (Kubernetes)

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: signlan-api
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: signlan-api
  template:
    metadata:
      labels:
        app: signlan-api
    spec:
      containers:
      - name: api
        image: signlan:1.0.1
        ports:
        - containerPort: 8000
        readinessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 20
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

---

## Scaling & Load Balancing

### Horizontal Scaling

```bash
# Docker Swarm
docker service scale signlan_api=5
docker service scale signlan_web=3 

# Kubernetes
kubectl scale deployment signlan-api --replicas=5
kubectl scale deployment signlan-web --replicas=3
```

### Nginx Load Balancer Configuration

```nginx
# /etc/nginx/nginx.conf
upstream api_backend {
    least_conn;
    server api1:8000 weight=5;
    server api2:8000 weight=5;
    server api3:8000 weight=5;
    server api4:8000 backup;
}

upstream websocket_backend {
    ip_hash;  # Sticky session for WebSocket
    server api1:8000;
    server api2:8000;
    server api3:8000;
}

server {
    listen 80;
    server_name example.com;
    
    # HTTP redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name example.com;
    
    ssl_certificate /etc/ssl/cert.pem;
    ssl_certificate_key /etc/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # REST API endpoints
    location /api/v1/ {
        proxy_pass http://api_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # WebSocket
    location /ws/ {
        proxy_pass http://websocket_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 86400;
    }
    
    # Frontend
    location / {
        proxy_pass http://web_frontend;
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Auto-Scaling Policy

```python
# scripts/auto_scale.py
import boto3
from datetime import datetime, timedelta

autoscaling = boto3.client('autoscaling')

def scale_policy():
    """Scale based on CPU utilization."""
    autoscaling.put_scaling_policy(
        AutoScalingGroupName='signlan-asg',
        PolicyName='scale-up-policy',
        PolicyType='TargetTrackingScaling',
        TargetTrackingConfiguration={
            'TargetValue': 70.0,  # 70% CPU
            'PredefinedMetricSpecification': {
                'PredefinedMetricType': 'ASGAverageCPUUtilization'
            },
            'ScaleOutCooldown': 300,
            'ScaleInCooldown': 600,
        }
    )

if __name__ == '__main__':
    scale_policy()
    print("Auto-scaling policy configured")
```

---

## Monitoring & Logging

### Application Monitoring Stack

```yaml
# docker-compose-monitoring.yml
version: '3.8'
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin

  loki:
    image: grafana/loki
    ports:
      - "3100:3100"
    volumes:
      - loki_data:/loki

  promtail:
    image: grafana/promtail
    volumes:
      - /var/log:/var/log
      - ./promtail-config.yaml:/etc/promtail/config.yml
    command: -config.file=/etc/promtail/config.yml
```

### Key Metrics to Track

```python
# backend/app/core/monitoring.py
from prometheus_client import Counter, Histogram, Gauge
import time

# Request metrics
request_count = Counter(
    'http_requests_total',
    'Total requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'Request latency',
    ['method', 'endpoint']
)

# WebSocket metrics
websocket_connections = Gauge(
    'websocket_connections_active',
    'Active WebSocket connections'
)

websocket_predictions = Counter(
    'websocket_predictions_total',
    'Total predictions served',
    ['status']
)

# Database metrics
db_query_duration = Histogram(
    'db_query_duration_seconds',
    'Database query latency',
    ['query_type']
)

# ML metrics
ml_inference_duration = Histogram(
    'ml_inference_duration_ms',
    'ML inference time',
    ['model']
)

ml_inference_errors = Counter(
    'ml_inference_errors_total',
    'ML inference errors',
    ['model', 'error_type']
)
```

### Logging Configuration

```yaml
# logging.yaml
version: 1
disable_existing_loggers: false

formatters:
  json:
    (): pythonjsonlogger.jsonlogger.JsonFormatter
    format: '%(timestamp)s %(name)s %(levelname)s %(message)s'

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: json
    stream: ext://sys.stdout

  file:
    class: logging.handlers.RotatingFileHandler
    level: DEBUG
    formatter: json
    filename: /var/log/signlan/app.log
    maxBytes: 10485760  # 10MB
    backupCount: 10

  syslog:
    class: logging.handlers.SysLogHandler
    level: WARNING
    formatter: json
    address: /dev/log

loggers:
  app:
    level: INFO
    handlers: [console, file, syslog]

root:
  level: INFO
  handlers: [console, file]
```

---

## Security Hardening

### SSL/TLS Configuration

```bash
# Generate self-signed cert for testing
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365

# Or use Let's Encrypt
certbot certonly --standalone -d example.com -d www.example.com

# Update certificate in Nginx
# Refresh every 90 days automatically with cron
0 0 1 * * certbot renew --quiet
```

### Security Headers

```python
# backend/app/main.py
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware

# Security headers middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        return response

app = FastAPI(middleware=[
    Middleware(SecurityHeadersMiddleware),
    Middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS),
])
```

### Database Security

```sql
-- Create restricted database user
CREATE USER app_user WITH ENCRYPTED PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE signlan_prod TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO app_user;

-- Restrict permissions
REVOKE CREATE ON DATABASE signlan_prod FROM PUBLIC;
REVOKE ALL ON SCHEMA public FROM PUBLIC;

-- Enable SSL for connections
ALTER DATABASE signlan_prod SET ssl = on;
```

### Secrets Management

```bash
# Use AWS Secrets Manager
aws secretsmanager create-secret --name signlan/prod/db_password \
  --secret-string "$(openssl rand -base64 32)"

# Or use Vault
vault kv put secret/signlan/prod db_password="secure_password"
```

---

## Rollback Procedures

### Quick Rollback (Docker)

```bash
#!/bin/bash
# rollback.sh

# 1. Identify issue
echo "Checking current version..."
curl http://localhost:8000/api/v1/health

# 2. Get previous image tag
PREVIOUS_TAG=$(docker images signlan --format "table {{.Tag}}" | sed -n '2p')

# 3. Rollback
docker service update --image signlan:$PREVIOUS_TAG signlan_api

# 4. Verify
sleep 10
curl -f http://localhost:8000/api/v1/health || exit 1

echo "Rollback completed to version $PREVIOUS_TAG"
```

### Database Rollback

```bash
# 1. Downgrade database schema
alembic downgrade -1

# 2. Restore from backup if needed
psql signlan_prod < backup_20260409_120000.sql

# 3. Verify data integrity
python scripts/validate_data.py
```

---

## Support & Troubleshooting

### Common Issues

#### API not responding

```bash
# Check container status
docker ps | grep signlan

# Check logs
docker logs signlan_api | tail -100

# Check database connection
psql $DATABASE_URL -c "SELECT 1"

# Check Redis connection
redis-cli -h $REDIS_HOST ping
```

#### High latency

```bash
# Check database query performance
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
ORDER BY mean_exec_time DESC LIMIT 10;

# Check connection pool usage
SELECT count(*) FROM pg_stat_activity;

# Check WebSocket connections
docker exec signlan_api curl http://localhost:8000/metrics | grep websocket_connections
```

#### Memory leak

```bash
# Monitor memory usage
docker stats signlan_api

# Generate memory profile
python -m memory_profiler backend/app/main.py

# Check for circular references
python scripts/check_memory_leaks.py
```

### Support Channels

- **Slack**: #signlan-production
- **On-call**: pagerduty.com/oncall/signlan
- **Documentation**: docs.example.com
- **Status page**: status.example.com

### SLA Commitments

| Metric | Target |
|--------|--------|
| Uptime | 99.9% |
| API Response Time | < 200ms (p95) |
| WebSocket Latency | < 50ms (p95) |
| MTTR | < 30 minutes |
| Deployment time | < 15 minutes |

---

**Document Version**: 1.0.0  
**Last Updated**: April 9, 2026  
**Next Review**: July 9, 2026
