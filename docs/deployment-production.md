# Production Deployment - Complete Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026
> **Cloud Provider**: AWS (Primary)
> **Region**: ap-south-1 (Mumbai)

---

## Table of Contents

1. [Infrastructure Overview](#1-infrastructure-overview)
2. [AWS Architecture](#2-aws-architecture)
3. [Kubernetes (EKS) Setup](#3-kubernetes-eks-setup)
4. [Docker Strategy](#4-docker-strategy)
5. [CI/CD Pipeline](#5-cicd-pipeline)
6. [Database Deployment](#6-database-deployment)
7. [Caching Layer](#7-caching-layer)
8. [API Gateway](#8-api-gateway)
9. [CDN & Static Assets](#9-cdn--static-assets)
10. [Monitoring & Observability](#10-monitoring--observability)
11. [Security](#11-security)
12. [Auto-Scaling](#12-auto-scaling)
13. [Disaster Recovery](#13-disaster-recovery)
14. [Environment Management](#14-environment-management)
15. [Mobile App Deployment](#15-mobile-app-deployment)
16. [Infrastructure as Code](#16-infrastructure-as-code)
17. [Cost Optimization](#17-cost-optimization)
18. [Deployment Checklist](#18-deployment-checklist)

---

## 1. Infrastructure Overview

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    PRODUCTION ARCHITECTURE                                       │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

                                         ┌─────────────┐
                                         │   Users     │
                                         │  (Mobile)   │
                                         └──────┬──────┘
                                                │
                                                ▼
                              ┌─────────────────────────────────┐
                              │        CloudFront CDN           │
                              │   (Static Assets, API Cache)    │
                              └─────────────────┬───────────────┘
                                                │
                              ┌─────────────────┴───────────────┐
                              │                                 │
                              ▼                                 ▼
                    ┌─────────────────┐               ┌─────────────────┐
                    │  AWS WAF        │               │   S3 Bucket     │
                    │  (Security)     │               │  (Static Files) │
                    └────────┬────────┘               └─────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Application    │
                    │  Load Balancer  │
                    │     (ALB)       │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   Kong API      │
                    │   Gateway       │
                    │  (Rate Limit)   │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   EKS Cluster   │ │   EKS Cluster   │ │   EKS Cluster   │
│                 │ │                 │ │                 │
│  ┌───────────┐  │ │  ┌───────────┐  │ │  ┌───────────┐  │
│  │  FastAPI  │  │ │  │  FastAPI  │  │ │  │  FastAPI  │  │
│  │  Pods     │  │ │  │  Pods     │  │ │  │  Pods     │  │
│  └───────────┘  │ │  └───────────┘  │ │  └───────────┘  │
│                 │ │                 │ │                 │
│  ┌───────────┐  │ │  ┌───────────┐  │ │  ┌───────────┐  │
│  │  Worker   │  │ │  │  Worker   │  │ │  │  Worker   │  │
│  │  Pods     │  │ │  │  Pods     │  │ │  │  Pods     │  │
│  └───────────┘  │ │  └───────────┘  │ │  └───────────┘  │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   RDS Postgres  │ │  ElastiCache    │ │   S3 Bucket     │
│   (Primary +    │ │  Redis Cluster  │ │  (Audio Files)  │
│    Replica)     │ │                 │ │                 │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

### 1.2 Component Summary

| Component | AWS Service | Purpose |
|-----------|-------------|---------|
| Container Orchestration | EKS (Kubernetes) | Run application containers |
| Database | RDS PostgreSQL | Primary data store |
| Cache | ElastiCache Redis | Session, caching, pub/sub |
| Object Storage | S3 | Audio files, static assets |
| CDN | CloudFront | Global content delivery |
| Load Balancer | ALB | Traffic distribution |
| API Gateway | Kong (on EKS) | Rate limiting, auth |
| DNS | Route 53 | Domain management |
| SSL | ACM | Certificate management |
| Secrets | Secrets Manager | API keys, credentials |
| Monitoring | CloudWatch + Prometheus | Metrics & logs |
| Security | WAF, Shield | DDoS protection |

---

## 2. AWS Architecture

### 2.1 VPC Design

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    VPC: 10.0.0.0/16                                              │
│                                    Region: ap-south-1 (Mumbai)                                  │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                                  │
│   Availability Zone: ap-south-1a          │   Availability Zone: ap-south-1b                   │
│                                           │                                                     │
│   ┌─────────────────────────────────┐     │   ┌─────────────────────────────────┐              │
│   │  Public Subnet: 10.0.1.0/24     │     │   │  Public Subnet: 10.0.2.0/24     │              │
│   │                                 │     │   │                                 │              │
│   │  - NAT Gateway                  │     │   │  - NAT Gateway                  │              │
│   │  - ALB Nodes                    │     │   │  - ALB Nodes                    │              │
│   │  - Bastion Host                 │     │   │                                 │              │
│   │                                 │     │   │                                 │              │
│   └─────────────────────────────────┘     │   └─────────────────────────────────┘              │
│                                           │                                                     │
│   ┌─────────────────────────────────┐     │   ┌─────────────────────────────────┐              │
│   │  Private Subnet: 10.0.11.0/24   │     │   │  Private Subnet: 10.0.12.0/24   │              │
│   │  (Application)                  │     │   │  (Application)                  │              │
│   │                                 │     │   │                                 │              │
│   │  - EKS Worker Nodes             │     │   │  - EKS Worker Nodes             │              │
│   │  - Application Pods             │     │   │  - Application Pods             │              │
│   │                                 │     │   │                                 │              │
│   └─────────────────────────────────┘     │   └─────────────────────────────────┘              │
│                                           │                                                     │
│   ┌─────────────────────────────────┐     │   ┌─────────────────────────────────┐              │
│   │  Private Subnet: 10.0.21.0/24   │     │   │  Private Subnet: 10.0.22.0/24   │              │
│   │  (Database)                     │     │   │  (Database)                     │              │
│   │                                 │     │   │                                 │              │
│   │  - RDS Primary                  │     │   │  - RDS Read Replica             │              │
│   │  - ElastiCache Primary          │     │   │  - ElastiCache Replica          │              │
│   │                                 │     │   │                                 │              │
│   └─────────────────────────────────┘     │   └─────────────────────────────────┘              │
│                                           │                                                     │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

Internet Gateway ←→ Public Subnets ←→ NAT Gateway ←→ Private Subnets
```

### 2.2 AWS Services Configuration

```yaml
# aws-services.yaml (Documentation)

VPC:
  cidr: 10.0.0.0/16
  enable_dns_hostnames: true
  enable_dns_support: true

Subnets:
  public:
    - cidr: 10.0.1.0/24
      az: ap-south-1a
    - cidr: 10.0.2.0/24
      az: ap-south-1b
  private_app:
    - cidr: 10.0.11.0/24
      az: ap-south-1a
    - cidr: 10.0.12.0/24
      az: ap-south-1b
  private_db:
    - cidr: 10.0.21.0/24
      az: ap-south-1a
    - cidr: 10.0.22.0/24
      az: ap-south-1b

EKS:
  cluster_name: speakeasy-prod
  kubernetes_version: "1.29"
  node_groups:
    - name: app-nodes
      instance_types: [t3.large, t3.xlarge]
      min_size: 3
      max_size: 20
      desired_size: 5
    - name: worker-nodes
      instance_types: [t3.medium]
      min_size: 2
      max_size: 10
      desired_size: 3

RDS:
  engine: postgres
  engine_version: "15.4"
  instance_class: db.r6g.large
  allocated_storage: 100
  max_allocated_storage: 500
  multi_az: true
  backup_retention_period: 30
  deletion_protection: true

ElastiCache:
  engine: redis
  engine_version: "7.0"
  node_type: cache.r6g.large
  num_cache_clusters: 2
  automatic_failover: true

S3:
  buckets:
    - name: speakeasy-audio-prod
      versioning: true
      lifecycle:
        - transition_to_ia: 30 days
        - transition_to_glacier: 90 days
    - name: speakeasy-static-prod
      versioning: true
      public: true (via CloudFront only)

CloudFront:
  origins:
    - s3: speakeasy-static-prod
    - alb: speakeasy-api-alb
  cache_behavior:
    - path: /static/*
      ttl: 86400
    - path: /api/*
      ttl: 0
      forward_headers: [Authorization]
```

---

## 3. Kubernetes (EKS) Setup

### 3.1 Cluster Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    EKS CLUSTER ARCHITECTURE                                      │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     NAMESPACES                                                   │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐    │
│  │  Namespace: speakeasy-prod                                                               │    │
│  │                                                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │    │
│  │  │   api-pod    │  │   api-pod    │  │   api-pod    │  │   api-pod    │   ... (HPA)     │    │
│  │  │   (FastAPI)  │  │   (FastAPI)  │  │   (FastAPI)  │  │   (FastAPI)  │                 │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘                 │    │
│  │                                                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                                   │    │
│  │  │ worker-pod   │  │ worker-pod   │  │ worker-pod   │   ... (HPA)                       │    │
│  │  │   (ARQ)      │  │   (ARQ)      │  │   (ARQ)      │                                   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                                   │    │
│  │                                                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐                                                     │    │
│  │  │  ws-pod      │  │  ws-pod      │   (WebSocket handlers)                              │    │
│  │  │ (WebSocket)  │  │ (WebSocket)  │                                                     │    │
│  │  └──────────────┘  └──────────────┘                                                     │    │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐    │
│  │  Namespace: kong                                                                         │    │
│  │                                                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                                   │    │
│  │  │  kong-pod    │  │  kong-pod    │  │  kong-pod    │   (API Gateway)                   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                                   │    │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────┐    │
│  │  Namespace: monitoring                                                                   │    │
│  │                                                                                          │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │    │
│  │  │  prometheus  │  │   grafana    │  │   loki       │  │   jaeger     │                 │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘                 │    │
│  └─────────────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Kubernetes Manifests

```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: speakeasy-prod
  labels:
    name: speakeasy-prod
    environment: production
```

```yaml
# k8s/api-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: speakeasy-prod
  labels:
    app: api
    version: v1
spec:
  replicas: 5
  selector:
    matchLabels:
      app: api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
  template:
    metadata:
      labels:
        app: api
        version: v1
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8000"
        prometheus.io/path: "/metrics"
    spec:
      serviceAccountName: api-service-account
      containers:
        - name: api
          image: 123456789.dkr.ecr.ap-south-1.amazonaws.com/speakeasy-api:v1.0.0
          imagePullPolicy: Always
          ports:
            - containerPort: 8000
              protocol: TCP
          env:
            - name: ENVIRONMENT
              value: "production"
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: db-credentials
                  key: url
            - name: REDIS_URL
              valueFrom:
                secretKeyRef:
                  name: redis-credentials
                  key: url
            - name: OPENAI_API_KEY
              valueFrom:
                secretKeyRef:
                  name: ai-credentials
                  key: openai-key
            - name: DEEPGRAM_API_KEY
              valueFrom:
                secretKeyRef:
                  name: ai-credentials
                  key: deepgram-key
            - name: ELEVENLABS_API_KEY
              valueFrom:
                secretKeyRef:
                  name: ai-credentials
                  key: elevenlabs-key
          resources:
            requests:
              cpu: "500m"
              memory: "512Mi"
            limits:
              cpu: "2000m"
              memory: "2Gi"
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 3
          lifecycle:
            preStop:
              exec:
                command: ["/bin/sh", "-c", "sleep 10"]
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
            - weight: 100
              podAffinityTerm:
                labelSelector:
                  matchExpressions:
                    - key: app
                      operator: In
                      values:
                        - api
                topologyKey: kubernetes.io/hostname
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: ScheduleAnyway
          labelSelector:
            matchLabels:
              app: api
```

```yaml
# k8s/api-service.yaml
apiVersion: v1
kind: Service
metadata:
  name: api-service
  namespace: speakeasy-prod
  labels:
    app: api
spec:
  type: ClusterIP
  ports:
    - port: 80
      targetPort: 8000
      protocol: TCP
      name: http
  selector:
    app: api
```

```yaml
# k8s/api-hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
  namespace: speakeasy-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 5
  maxReplicas: 50
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Percent
          value: 10
          periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
        - type: Percent
          value: 100
          periodSeconds: 15
        - type: Pods
          value: 4
          periodSeconds: 15
      selectPolicy: Max
```

```yaml
# k8s/worker-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: worker
  namespace: speakeasy-prod
  labels:
    app: worker
spec:
  replicas: 3
  selector:
    matchLabels:
      app: worker
  template:
    metadata:
      labels:
        app: worker
    spec:
      serviceAccountName: worker-service-account
      containers:
        - name: worker
          image: 123456789.dkr.ecr.ap-south-1.amazonaws.com/speakeasy-worker:v1.0.0
          command: ["arq", "app.tasks.worker.WorkerSettings"]
          env:
            - name: ENVIRONMENT
              value: "production"
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: db-credentials
                  key: url
            - name: REDIS_URL
              valueFrom:
                secretKeyRef:
                  name: redis-credentials
                  key: url
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "1000m"
              memory: "1Gi"
```

```yaml
# k8s/websocket-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: websocket
  namespace: speakeasy-prod
  labels:
    app: websocket
spec:
  replicas: 3
  selector:
    matchLabels:
      app: websocket
  template:
    metadata:
      labels:
        app: websocket
    spec:
      containers:
        - name: websocket
          image: 123456789.dkr.ecr.ap-south-1.amazonaws.com/speakeasy-api:v1.0.0
          command: ["uvicorn", "app.websocket.main:app", "--host", "0.0.0.0", "--port", "8001"]
          ports:
            - containerPort: 8001
          env:
            - name: REDIS_URL
              valueFrom:
                secretKeyRef:
                  name: redis-credentials
                  key: url
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "1000m"
              memory: "1Gi"
```

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api-ingress
  namespace: speakeasy-prod
  annotations:
    kubernetes.io/ingress.class: alb
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
    alb.ingress.kubernetes.io/certificate-arn: arn:aws:acm:ap-south-1:123456789:certificate/xxx
    alb.ingress.kubernetes.io/ssl-policy: ELBSecurityPolicy-TLS-1-2-2017-01
    alb.ingress.kubernetes.io/listen-ports: '[{"HTTP": 80}, {"HTTPS": 443}]'
    alb.ingress.kubernetes.io/ssl-redirect: '443'
    alb.ingress.kubernetes.io/healthcheck-path: /health
    alb.ingress.kubernetes.io/healthcheck-interval-seconds: '15'
    alb.ingress.kubernetes.io/healthcheck-timeout-seconds: '5'
    alb.ingress.kubernetes.io/healthy-threshold-count: '2'
    alb.ingress.kubernetes.io/unhealthy-threshold-count: '2'
spec:
  rules:
    - host: api.speakeasy.app
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: kong-proxy
                port:
                  number: 80
    - host: ws.speakeasy.app
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: websocket-service
                port:
                  number: 80
```

```yaml
# k8s/secrets.yaml (Use external secrets operator in production)
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: db-credentials
  namespace: speakeasy-prod
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager
    kind: ClusterSecretStore
  target:
    name: db-credentials
  data:
    - secretKey: url
      remoteRef:
        key: speakeasy/prod/database
        property: url
---
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: ai-credentials
  namespace: speakeasy-prod
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: aws-secrets-manager
    kind: ClusterSecretStore
  target:
    name: ai-credentials
  data:
    - secretKey: openai-key
      remoteRef:
        key: speakeasy/prod/ai
        property: openai_api_key
    - secretKey: deepgram-key
      remoteRef:
        key: speakeasy/prod/ai
        property: deepgram_api_key
    - secretKey: elevenlabs-key
      remoteRef:
        key: speakeasy/prod/ai
        property: elevenlabs_api_key
```

---

## 4. Docker Strategy

### 4.1 Backend Dockerfile

```dockerfile
# backend/Dockerfile

# ============================================
# Stage 1: Builder
# ============================================
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# ============================================
# Stage 2: Runtime
# ============================================
FROM python:3.11-slim as runtime

# Create non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder
COPY --from=builder /app/wheels /wheels
RUN pip install --no-cache /wheels/*

# Copy application code
COPY --chown=appuser:appgroup . .

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### 4.2 Docker Compose for Local Development

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=development
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/speakeasy
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - ENVIRONMENT=development
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/speakeasy
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    command: arq app.tasks.worker.WorkerSettings

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=speakeasy
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  postgres_data:
  redis_data:
  grafana_data:
```

### 4.3 ECR Repository Setup

```bash
#!/bin/bash
# scripts/setup-ecr.sh

AWS_REGION="ap-south-1"
AWS_ACCOUNT_ID="123456789012"

# Create repositories
aws ecr create-repository \
    --repository-name speakeasy-api \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256 \
    --region $AWS_REGION

aws ecr create-repository \
    --repository-name speakeasy-worker \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256 \
    --region $AWS_REGION

# Set lifecycle policy (keep last 10 images)
aws ecr put-lifecycle-policy \
    --repository-name speakeasy-api \
    --lifecycle-policy-text '{
        "rules": [
            {
                "rulePriority": 1,
                "description": "Keep last 10 images",
                "selection": {
                    "tagStatus": "any",
                    "countType": "imageCountMoreThan",
                    "countNumber": 10
                },
                "action": {
                    "type": "expire"
                }
            }
        ]
    }' \
    --region $AWS_REGION
```

---

## 5. CI/CD Pipeline

### 5.1 GitHub Actions - Main Pipeline

```yaml
# .github/workflows/main.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

env:
  AWS_REGION: ap-south-1
  ECR_REPOSITORY_API: speakeasy-api
  ECR_REPOSITORY_WORKER: speakeasy-worker
  EKS_CLUSTER_NAME: speakeasy-prod

jobs:
  # ============================================
  # Job 1: Test
  # ============================================
  test:
    name: Run Tests
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

      redis:
        image: redis:7
        ports:
          - 6379:6379
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install -r requirements-dev.txt

      - name: Run linting
        run: |
          cd backend
          ruff check .
          mypy app/

      - name: Run tests
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/test
          REDIS_URL: redis://localhost:6379/0
          ENVIRONMENT: test
        run: |
          cd backend
          pytest --cov=app --cov-report=xml --cov-report=html

      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          file: ./backend/coverage.xml

  # ============================================
  # Job 2: Security Scan
  # ============================================
  security:
    name: Security Scan
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          severity: 'CRITICAL,HIGH'
          exit-code: '1'

      - name: Run Bandit security linter
        run: |
          pip install bandit
          bandit -r backend/app -ll

  # ============================================
  # Job 3: Build and Push
  # ============================================
  build:
    name: Build and Push
    runs-on: ubuntu-latest
    needs: [test, security]
    if: github.ref == 'refs/heads/main' || github.ref == 'refs/heads/develop'

    outputs:
      image_tag: ${{ steps.meta.outputs.version }}

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ steps.login-ecr.outputs.registry }}/${{ env.ECR_REPOSITORY_API }}
          tags: |
            type=sha,prefix=
            type=ref,event=branch
            type=semver,pattern={{version}}

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Build and push API image
        uses: docker/build-push-action@v5
        with:
          context: ./backend
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
          build-args: |
            BUILD_DATE=${{ github.event.head_commit.timestamp }}
            VCS_REF=${{ github.sha }}

      - name: Run Trivy on image
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: ${{ steps.login-ecr.outputs.registry }}/${{ env.ECR_REPOSITORY_API }}:${{ github.sha }}
          format: 'table'
          exit-code: '1'
          ignore-unfixed: true
          severity: 'CRITICAL,HIGH'

  # ============================================
  # Job 4: Deploy to Staging
  # ============================================
  deploy-staging:
    name: Deploy to Staging
    runs-on: ubuntu-latest
    needs: build
    if: github.ref == 'refs/heads/develop'
    environment: staging

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Update kubeconfig
        run: |
          aws eks update-kubeconfig --name speakeasy-staging --region ${{ env.AWS_REGION }}

      - name: Deploy to Kubernetes
        run: |
          kubectl set image deployment/api api=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_API }}:${{ github.sha }} -n speakeasy-staging
          kubectl set image deployment/worker worker=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_WORKER }}:${{ github.sha }} -n speakeasy-staging
          kubectl rollout status deployment/api -n speakeasy-staging --timeout=300s

      - name: Run smoke tests
        run: |
          ./scripts/smoke-test.sh https://api-staging.speakeasy.app

  # ============================================
  # Job 5: Deploy to Production
  # ============================================
  deploy-production:
    name: Deploy to Production
    runs-on: ubuntu-latest
    needs: build
    if: github.ref == 'refs/heads/main'
    environment: production

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Update kubeconfig
        run: |
          aws eks update-kubeconfig --name ${{ env.EKS_CLUSTER_NAME }} --region ${{ env.AWS_REGION }}

      - name: Deploy with canary
        run: |
          # Update canary deployment (10% traffic)
          kubectl set image deployment/api-canary api=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_API }}:${{ github.sha }} -n speakeasy-prod
          kubectl rollout status deployment/api-canary -n speakeasy-prod --timeout=300s

          # Wait and monitor
          sleep 120

          # Check error rates
          ERROR_RATE=$(kubectl exec -n monitoring prometheus-0 -- \
            curl -s 'localhost:9090/api/v1/query?query=rate(http_requests_total{status=~"5.."}[5m])' | jq '.data.result[0].value[1]')

          if (( $(echo "$ERROR_RATE > 0.01" | bc -l) )); then
            echo "High error rate detected, rolling back canary"
            kubectl rollout undo deployment/api-canary -n speakeasy-prod
            exit 1
          fi

          # Full rollout
          kubectl set image deployment/api api=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_API }}:${{ github.sha }} -n speakeasy-prod
          kubectl set image deployment/worker worker=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_WORKER }}:${{ github.sha }} -n speakeasy-prod
          kubectl set image deployment/websocket websocket=${{ secrets.ECR_REGISTRY }}/${{ env.ECR_REPOSITORY_API }}:${{ github.sha }} -n speakeasy-prod

          kubectl rollout status deployment/api -n speakeasy-prod --timeout=300s

      - name: Notify Slack
        uses: slackapi/slack-github-action@v1.24.0
        with:
          payload: |
            {
              "text": "Production deployment completed",
              "blocks": [
                {
                  "type": "section",
                  "text": {
                    "type": "mrkdwn",
                    "text": "✅ *Production Deployment Successful*\n\n*Commit:* ${{ github.sha }}\n*Author:* ${{ github.actor }}"
                  }
                }
              ]
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

### 5.2 Database Migration Pipeline

```yaml
# .github/workflows/db-migration.yml
name: Database Migration

on:
  workflow_dispatch:
    inputs:
      environment:
        description: 'Environment to run migration'
        required: true
        default: 'staging'
        type: choice
        options:
          - staging
          - production
      action:
        description: 'Migration action'
        required: true
        default: 'upgrade'
        type: choice
        options:
          - upgrade
          - downgrade
          - history

jobs:
  migrate:
    name: Run Migration
    runs-on: ubuntu-latest
    environment: ${{ github.event.inputs.environment }}

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ap-south-1

      - name: Get database credentials
        run: |
          DB_URL=$(aws secretsmanager get-secret-value \
            --secret-id speakeasy/${{ github.event.inputs.environment }}/database \
            --query SecretString --output text | jq -r .url)
          echo "::add-mask::$DB_URL"
          echo "DATABASE_URL=$DB_URL" >> $GITHUB_ENV

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          cd backend
          pip install alembic psycopg2-binary sqlalchemy

      - name: Run migration
        run: |
          cd backend
          if [ "${{ github.event.inputs.action }}" == "upgrade" ]; then
            alembic upgrade head
          elif [ "${{ github.event.inputs.action }}" == "downgrade" ]; then
            alembic downgrade -1
          else
            alembic history
          fi
```

### 5.3 Flutter Mobile Build Pipeline

```yaml
# .github/workflows/mobile.yml
name: Mobile Build

on:
  push:
    branches: [main]
    paths:
      - 'mobile/**'
  workflow_dispatch:
    inputs:
      platform:
        description: 'Build platform'
        required: true
        default: 'both'
        type: choice
        options:
          - android
          - ios
          - both

jobs:
  # ============================================
  # Android Build
  # ============================================
  build-android:
    name: Build Android
    runs-on: ubuntu-latest
    if: github.event.inputs.platform != 'ios'

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Java
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Set up Flutter
        uses: subosito/flutter-action@v2
        with:
          flutter-version: '3.19.0'
          channel: 'stable'
          cache: true

      - name: Install dependencies
        run: |
          cd mobile
          flutter pub get

      - name: Run tests
        run: |
          cd mobile
          flutter test

      - name: Decode keystore
        run: |
          echo "${{ secrets.ANDROID_KEYSTORE }}" | base64 -d > mobile/android/app/keystore.jks

      - name: Build APK
        env:
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        run: |
          cd mobile
          flutter build apk --release

      - name: Build App Bundle
        env:
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        run: |
          cd mobile
          flutter build appbundle --release

      - name: Upload to Play Store (Internal)
        uses: r0adkll/upload-google-play@v1
        with:
          serviceAccountJsonPlainText: ${{ secrets.GOOGLE_PLAY_SERVICE_ACCOUNT }}
          packageName: com.speakeasy.app
          releaseFiles: mobile/build/app/outputs/bundle/release/app-release.aab
          track: internal
          status: completed

  # ============================================
  # iOS Build
  # ============================================
  build-ios:
    name: Build iOS
    runs-on: macos-latest
    if: github.event.inputs.platform != 'android'

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Flutter
        uses: subosito/flutter-action@v2
        with:
          flutter-version: '3.19.0'
          channel: 'stable'
          cache: true

      - name: Install dependencies
        run: |
          cd mobile
          flutter pub get

      - name: Install CocoaPods
        run: |
          cd mobile/ios
          pod install

      - name: Import certificates
        uses: apple-actions/import-codesign-certs@v2
        with:
          p12-file-base64: ${{ secrets.IOS_CERTIFICATES }}
          p12-password: ${{ secrets.IOS_CERTIFICATES_PASSWORD }}

      - name: Import provisioning profile
        uses: apple-actions/download-provisioning-profiles@v1
        with:
          bundle-id: com.speakeasy.app
          issuer-id: ${{ secrets.APPSTORE_ISSUER_ID }}
          api-key-id: ${{ secrets.APPSTORE_KEY_ID }}
          api-private-key: ${{ secrets.APPSTORE_PRIVATE_KEY }}

      - name: Build IPA
        run: |
          cd mobile
          flutter build ipa --release --export-options-plist=ios/ExportOptions.plist

      - name: Upload to TestFlight
        uses: apple-actions/upload-testflight-build@v1
        with:
          app-path: mobile/build/ios/ipa/speakeasy.ipa
          issuer-id: ${{ secrets.APPSTORE_ISSUER_ID }}
          api-key-id: ${{ secrets.APPSTORE_KEY_ID }}
          api-private-key: ${{ secrets.APPSTORE_PRIVATE_KEY }}
```

---

## 6. Database Deployment

### 6.1 RDS Configuration

```hcl
# terraform/modules/rds/main.tf

resource "aws_db_subnet_group" "main" {
  name       = "${var.project}-db-subnet-group"
  subnet_ids = var.private_subnet_ids

  tags = {
    Name = "${var.project}-db-subnet-group"
  }
}

resource "aws_security_group" "rds" {
  name        = "${var.project}-rds-sg"
  description = "Security group for RDS"
  vpc_id      = var.vpc_id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [var.eks_security_group_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project}-rds-sg"
  }
}

resource "aws_db_parameter_group" "main" {
  family = "postgres15"
  name   = "${var.project}-pg-params"

  parameter {
    name  = "log_statement"
    value = "all"
  }

  parameter {
    name  = "log_min_duration_statement"
    value = "1000"
  }

  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }

  parameter {
    name  = "max_connections"
    value = "500"
  }

  parameter {
    name  = "work_mem"
    value = "16384"
  }
}

resource "aws_db_instance" "main" {
  identifier = "${var.project}-db"

  engine               = "postgres"
  engine_version       = "15.4"
  instance_class       = var.instance_class
  allocated_storage    = var.allocated_storage
  max_allocated_storage = var.max_allocated_storage
  storage_type         = "gp3"
  storage_encrypted    = true
  kms_key_id          = var.kms_key_arn

  db_name  = var.database_name
  username = var.master_username
  password = var.master_password

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  parameter_group_name   = aws_db_parameter_group.main.name

  multi_az               = true
  publicly_accessible    = false

  backup_retention_period = 30
  backup_window          = "03:00-04:00"
  maintenance_window     = "Mon:04:00-Mon:05:00"

  deletion_protection = true
  skip_final_snapshot = false
  final_snapshot_identifier = "${var.project}-final-snapshot"

  performance_insights_enabled          = true
  performance_insights_retention_period = 7

  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_monitoring.arn

  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]

  tags = {
    Name        = "${var.project}-db"
    Environment = var.environment
  }
}

# Read Replica
resource "aws_db_instance" "replica" {
  identifier = "${var.project}-db-replica"

  replicate_source_db = aws_db_instance.main.identifier
  instance_class      = var.replica_instance_class

  storage_encrypted = true
  kms_key_id       = var.kms_key_arn

  vpc_security_group_ids = [aws_security_group.rds.id]
  parameter_group_name   = aws_db_parameter_group.main.name

  multi_az            = false
  publicly_accessible = false

  performance_insights_enabled = true

  tags = {
    Name        = "${var.project}-db-replica"
    Environment = var.environment
  }
}
```

### 6.2 Database Backup Strategy

```yaml
# Backup Strategy

Automated Backups:
  retention: 30 days
  window: 03:00-04:00 UTC

Manual Snapshots:
  - Before major deployments
  - Before schema migrations
  - Weekly manual snapshot (retained 90 days)

Point-in-Time Recovery:
  enabled: true
  retention: 30 days

Cross-Region Backup:
  enabled: true
  destination: ap-southeast-1 (Singapore)
  frequency: Daily

Backup Verification:
  frequency: Weekly
  method: Restore to test instance
  automated: true (via Lambda)
```

---

## 7. Caching Layer

### 7.1 ElastiCache Redis Configuration

```hcl
# terraform/modules/elasticache/main.tf

resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.project}-redis-subnet-group"
  subnet_ids = var.private_subnet_ids
}

resource "aws_security_group" "redis" {
  name        = "${var.project}-redis-sg"
  description = "Security group for Redis"
  vpc_id      = var.vpc_id

  ingress {
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [var.eks_security_group_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_elasticache_parameter_group" "main" {
  name   = "${var.project}-redis-params"
  family = "redis7"

  parameter {
    name  = "maxmemory-policy"
    value = "volatile-lru"
  }

  parameter {
    name  = "notify-keyspace-events"
    value = "Ex"
  }
}

resource "aws_elasticache_replication_group" "main" {
  replication_group_id = "${var.project}-redis"
  description          = "Redis cluster for ${var.project}"

  node_type            = var.node_type
  num_cache_clusters   = 2
  port                 = 6379

  engine               = "redis"
  engine_version       = "7.0"
  parameter_group_name = aws_elasticache_parameter_group.main.name

  subnet_group_name  = aws_elasticache_subnet_group.main.name
  security_group_ids = [aws_security_group.redis.id]

  automatic_failover_enabled = true
  multi_az_enabled          = true

  at_rest_encryption_enabled = true
  transit_encryption_enabled = true
  auth_token                = var.auth_token

  snapshot_retention_limit = 7
  snapshot_window         = "05:00-06:00"
  maintenance_window      = "mon:06:00-mon:07:00"

  auto_minor_version_upgrade = true

  tags = {
    Name        = "${var.project}-redis"
    Environment = var.environment
  }
}
```

---

## 8. API Gateway

### 8.1 Kong Configuration

```yaml
# k8s/kong/values.yaml (Helm)
image:
  repository: kong
  tag: "3.4"

env:
  database: "off"
  nginx_worker_processes: "2"
  proxy_access_log: "/dev/stdout"
  admin_access_log: "/dev/stdout"
  proxy_error_log: "/dev/stderr"
  admin_error_log: "/dev/stderr"

ingressController:
  enabled: true
  installCRDs: false

proxy:
  enabled: true
  type: ClusterIP
  http:
    enabled: true
    containerPort: 8000
  tls:
    enabled: true
    containerPort: 8443

admin:
  enabled: true
  type: ClusterIP
  http:
    enabled: true
    containerPort: 8001

resources:
  requests:
    cpu: 500m
    memory: 512Mi
  limits:
    cpu: 2000m
    memory: 2Gi

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
```

```yaml
# k8s/kong/plugins.yaml
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: rate-limiting
  namespace: kong
plugin: rate-limiting
config:
  minute: 100
  hour: 5000
  policy: redis
  redis_host: redis-master.speakeasy-prod.svc.cluster.local
  redis_port: 6379
---
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: jwt-auth
  namespace: kong
plugin: jwt
config:
  claims_to_verify:
    - exp
---
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: cors
  namespace: kong
plugin: cors
config:
  origins:
    - "*"
  methods:
    - GET
    - POST
    - PUT
    - PATCH
    - DELETE
    - OPTIONS
  headers:
    - Authorization
    - Content-Type
  exposed_headers:
    - X-Request-Id
  max_age: 3600
---
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: request-transformer
  namespace: kong
plugin: request-transformer
config:
  add:
    headers:
      - "X-Request-Id:$(uuid)"
---
apiVersion: configuration.konghq.com/v1
kind: KongPlugin
metadata:
  name: prometheus
  namespace: kong
plugin: prometheus
config:
  status_code_metrics: true
  latency_metrics: true
  bandwidth_metrics: true
  upstream_health_metrics: true
```

---

## 9. CDN & Static Assets

### 9.1 CloudFront Distribution

```hcl
# terraform/modules/cloudfront/main.tf

resource "aws_cloudfront_distribution" "main" {
  enabled             = true
  is_ipv6_enabled    = true
  comment            = "${var.project} CDN"
  default_root_object = "index.html"
  price_class        = "PriceClass_200"
  aliases            = [var.domain_name, "www.${var.domain_name}"]

  # Origin: S3 Static Assets
  origin {
    domain_name              = aws_s3_bucket.static.bucket_regional_domain_name
    origin_id                = "S3-Static"
    origin_access_control_id = aws_cloudfront_origin_access_control.main.id
  }

  # Origin: ALB API
  origin {
    domain_name = var.alb_dns_name
    origin_id   = "ALB-API"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  # Origin: S3 Audio Files
  origin {
    domain_name              = aws_s3_bucket.audio.bucket_regional_domain_name
    origin_id                = "S3-Audio"
    origin_access_control_id = aws_cloudfront_origin_access_control.main.id
  }

  # Default behavior: Static assets
  default_cache_behavior {
    allowed_methods  = ["GET", "HEAD", "OPTIONS"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = "S3-Static"

    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }

    viewer_protocol_policy = "redirect-to-https"
    min_ttl                = 0
    default_ttl            = 86400
    max_ttl                = 31536000
    compress               = true
  }

  # API behavior: No caching
  ordered_cache_behavior {
    path_pattern     = "/api/*"
    allowed_methods  = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = "ALB-API"

    forwarded_values {
      query_string = true
      headers      = ["Authorization", "Origin", "Accept", "Content-Type"]
      cookies {
        forward = "all"
      }
    }

    viewer_protocol_policy = "https-only"
    min_ttl                = 0
    default_ttl            = 0
    max_ttl                = 0
  }

  # WebSocket behavior
  ordered_cache_behavior {
    path_pattern     = "/ws/*"
    allowed_methods  = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = "ALB-API"

    forwarded_values {
      query_string = true
      headers      = ["*"]
      cookies {
        forward = "all"
      }
    }

    viewer_protocol_policy = "https-only"
    min_ttl                = 0
    default_ttl            = 0
    max_ttl                = 0
  }

  # Audio files behavior
  ordered_cache_behavior {
    path_pattern     = "/audio/*"
    allowed_methods  = ["GET", "HEAD", "OPTIONS"]
    cached_methods   = ["GET", "HEAD"]
    target_origin_id = "S3-Audio"

    forwarded_values {
      query_string = true
      headers      = ["Origin"]
      cookies {
        forward = "none"
      }
    }

    viewer_protocol_policy = "https-only"
    min_ttl                = 0
    default_ttl            = 86400
    max_ttl                = 604800
    compress               = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = var.acm_certificate_arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }

  web_acl_id = var.waf_acl_arn

  tags = {
    Name        = "${var.project}-cdn"
    Environment = var.environment
  }
}
```

---

## 10. Monitoring & Observability

### 10.1 Monitoring Stack Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    OBSERVABILITY STACK                                           │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

                                    ┌─────────────────┐
                                    │                 │
                                    │    Grafana      │ ◄─── Dashboards & Alerts
                                    │                 │
                                    └────────┬────────┘
                                             │
                    ┌────────────────────────┼────────────────────────┐
                    │                        │                        │
                    ▼                        ▼                        ▼
           ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
           │                 │     │                 │     │                 │
           │   Prometheus    │     │      Loki       │     │     Jaeger      │
           │                 │     │                 │     │                 │
           │    (Metrics)    │     │     (Logs)      │     │   (Tracing)     │
           │                 │     │                 │     │                 │
           └────────┬────────┘     └────────┬────────┘     └────────┬────────┘
                    │                        │                        │
                    │                        │                        │
    ┌───────────────┴───────────────┐       │                        │
    │               │               │       │                        │
    ▼               ▼               ▼       ▼                        ▼
┌────────┐   ┌────────┐   ┌────────┐   ┌────────┐            ┌────────┐
│  API   │   │ Worker │   │ Redis  │   │Promtail│            │ OTEL   │
│  Pods  │   │  Pods  │   │  Pods  │   │  Pods  │            │Collector│
│        │   │        │   │        │   │        │            │        │
│/metrics│   │/metrics│   │/metrics│   │(logs)  │            │(traces)│
└────────┘   └────────┘   └────────┘   └────────┘            └────────┘


External Services:
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│     Sentry      │     │   PagerDuty     │     │     Slack       │
│                 │     │                 │     │                 │
│  (Error Track)  │     │   (Alerting)    │     │  (Notifications)│
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

### 10.2 Prometheus Configuration

```yaml
# k8s/monitoring/prometheus-values.yaml (Helm)
alertmanager:
  enabled: true
  config:
    global:
      slack_api_url: '${SLACK_WEBHOOK_URL}'
      pagerduty_url: 'https://events.pagerduty.com/v2/enqueue'

    route:
      group_by: ['alertname', 'cluster', 'service']
      group_wait: 10s
      group_interval: 10s
      repeat_interval: 1h
      receiver: 'slack-notifications'
      routes:
        - match:
            severity: critical
          receiver: 'pagerduty-critical'
        - match:
            severity: warning
          receiver: 'slack-notifications'

    receivers:
      - name: 'slack-notifications'
        slack_configs:
          - channel: '#alerts'
            send_resolved: true
            title: '{{ .Status | toUpper }}: {{ .CommonLabels.alertname }}'
            text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'

      - name: 'pagerduty-critical'
        pagerduty_configs:
          - service_key: '${PAGERDUTY_SERVICE_KEY}'
            severity: critical

prometheus:
  prometheusSpec:
    retention: 15d
    storageSpec:
      volumeClaimTemplate:
        spec:
          storageClassName: gp3
          accessModes: ["ReadWriteOnce"]
          resources:
            requests:
              storage: 100Gi

    additionalScrapeConfigs:
      - job_name: 'kubernetes-pods'
        kubernetes_sd_configs:
          - role: pod
        relabel_configs:
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
            action: keep
            regex: true
```

### 10.3 Key Metrics & Alerts

```yaml
# k8s/monitoring/alerts.yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: speakeasy-alerts
  namespace: monitoring
spec:
  groups:
    - name: api
      rules:
        # High Error Rate
        - alert: HighErrorRate
          expr: |
            sum(rate(http_requests_total{status=~"5.."}[5m]))
            / sum(rate(http_requests_total[5m])) > 0.05
          for: 5m
          labels:
            severity: critical
          annotations:
            summary: "High error rate detected"
            description: "Error rate is {{ $value | humanizePercentage }}"

        # High Latency
        - alert: HighLatency
          expr: |
            histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le)) > 2
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "High latency detected"
            description: "95th percentile latency is {{ $value | humanizeDuration }}"

        # Pod Restarts
        - alert: HighPodRestarts
          expr: |
            increase(kube_pod_container_status_restarts_total{namespace="speakeasy-prod"}[1h]) > 5
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "High pod restart rate"
            description: "Pod {{ $labels.pod }} has restarted {{ $value }} times in the last hour"

    - name: database
      rules:
        # Database Connection Pool
        - alert: DatabaseConnectionPoolExhausted
          expr: |
            pg_stat_activity_count / pg_settings_max_connections > 0.8
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "Database connection pool near exhaustion"
            description: "{{ $value | humanizePercentage }} of connections in use"

        # Slow Queries
        - alert: SlowQueries
          expr: |
            rate(pg_stat_statements_seconds_total[5m]) > 1
          for: 10m
          labels:
            severity: warning
          annotations:
            summary: "Slow database queries detected"

    - name: ai-services
      rules:
        # AI Provider Errors
        - alert: AIProviderErrors
          expr: |
            sum(rate(ai_provider_errors_total[5m])) by (provider) > 0.1
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "AI provider {{ $labels.provider }} experiencing errors"

        # STT Latency
        - alert: HighSTTLatency
          expr: |
            histogram_quantile(0.95, sum(rate(stt_processing_seconds_bucket[5m])) by (le)) > 3
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "High STT processing latency"

    - name: infrastructure
      rules:
        # Node Memory
        - alert: NodeMemoryPressure
          expr: |
            (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes) > 0.85
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "Node {{ $labels.instance }} memory pressure"

        # Disk Space
        - alert: DiskSpaceLow
          expr: |
            (1 - node_filesystem_avail_bytes / node_filesystem_size_bytes) > 0.85
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "Low disk space on {{ $labels.instance }}"
```

### 10.4 Grafana Dashboards

```yaml
# Key Dashboards to Create:

1. API Overview Dashboard:
   - Request rate (RPS)
   - Error rate (%)
   - Latency percentiles (p50, p95, p99)
   - Active connections
   - Requests by endpoint
   - Error breakdown by status code

2. AI Services Dashboard:
   - STT processing time
   - LLM response time
   - TTS generation time
   - Provider health status
   - Token usage
   - Cost tracking

3. Infrastructure Dashboard:
   - CPU usage by pod
   - Memory usage by pod
   - Network I/O
   - Disk usage
   - Pod status

4. Database Dashboard:
   - Query latency
   - Connection pool usage
   - Active queries
   - Replication lag
   - Cache hit ratio

5. Business Metrics Dashboard:
   - Active users
   - Conversations started
   - Messages exchanged
   - Average session duration
   - User retention
```

### 10.5 Sentry Integration

```python
# backend/app/core/sentry.py

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.httpx import HttpxIntegration

from app.core.config import settings


def init_sentry():
    if settings.SENTRY_DSN:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.ENVIRONMENT,
            release=settings.VERSION,
            traces_sample_rate=0.1,  # 10% of transactions
            profiles_sample_rate=0.1,  # 10% profiling
            integrations=[
                FastApiIntegration(transaction_style="endpoint"),
                SqlalchemyIntegration(),
                RedisIntegration(),
                HttpxIntegration(),
            ],
            before_send=before_send,
            before_send_transaction=before_send_transaction,
        )


def before_send(event, hint):
    # Filter out health check errors
    if "health" in event.get("request", {}).get("url", ""):
        return None

    # Add custom context
    event["contexts"]["custom"] = {
        "environment": settings.ENVIRONMENT,
        "region": settings.AWS_REGION,
    }

    return event


def before_send_transaction(event, hint):
    # Filter out health check transactions
    if event.get("transaction", "").startswith("/health"):
        return None
    return event
```

---

## 11. Security

### 11.1 AWS WAF Configuration

```hcl
# terraform/modules/waf/main.tf

resource "aws_wafv2_web_acl" "main" {
  name        = "${var.project}-waf"
  description = "WAF for ${var.project}"
  scope       = "CLOUDFRONT"

  default_action {
    allow {}
  }

  # Rate limiting rule
  rule {
    name     = "RateLimitRule"
    priority = 1

    override_action {
      none {}
    }

    statement {
      rate_based_statement {
        limit              = 2000
        aggregate_key_type = "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "RateLimitRule"
      sampled_requests_enabled  = true
    }
  }

  # AWS Managed Rules - Common Rule Set
  rule {
    name     = "AWSManagedRulesCommonRuleSet"
    priority = 2

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "AWSManagedRulesCommonRuleSet"
      sampled_requests_enabled  = true
    }
  }

  # AWS Managed Rules - Known Bad Inputs
  rule {
    name     = "AWSManagedRulesKnownBadInputsRuleSet"
    priority = 3

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesKnownBadInputsRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "AWSManagedRulesKnownBadInputsRuleSet"
      sampled_requests_enabled  = true
    }
  }

  # SQL Injection Rule
  rule {
    name     = "AWSManagedRulesSQLiRuleSet"
    priority = 4

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesSQLiRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "AWSManagedRulesSQLiRuleSet"
      sampled_requests_enabled  = true
    }
  }

  # Bot Control
  rule {
    name     = "AWSManagedRulesBotControlRuleSet"
    priority = 5

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesBotControlRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name               = "AWSManagedRulesBotControlRuleSet"
      sampled_requests_enabled  = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name               = "${var.project}-waf"
    sampled_requests_enabled  = true
  }

  tags = {
    Name        = "${var.project}-waf"
    Environment = var.environment
  }
}
```

### 11.2 Secrets Management

```hcl
# terraform/modules/secrets/main.tf

# Database credentials
resource "aws_secretsmanager_secret" "database" {
  name                    = "${var.project}/${var.environment}/database"
  recovery_window_in_days = 30

  tags = {
    Environment = var.environment
  }
}

resource "aws_secretsmanager_secret_version" "database" {
  secret_id = aws_secretsmanager_secret.database.id
  secret_string = jsonencode({
    url      = "postgresql://${var.db_username}:${var.db_password}@${var.db_host}:5432/${var.db_name}"
    username = var.db_username
    password = var.db_password
    host     = var.db_host
    port     = 5432
    database = var.db_name
  })
}

# AI API keys
resource "aws_secretsmanager_secret" "ai" {
  name                    = "${var.project}/${var.environment}/ai"
  recovery_window_in_days = 30

  tags = {
    Environment = var.environment
  }
}

resource "aws_secretsmanager_secret_version" "ai" {
  secret_id = aws_secretsmanager_secret.ai.id
  secret_string = jsonencode({
    openai_api_key     = var.openai_api_key
    deepgram_api_key   = var.deepgram_api_key
    elevenlabs_api_key = var.elevenlabs_api_key
    azure_speech_key   = var.azure_speech_key
  })
}

# JWT secret
resource "aws_secretsmanager_secret" "jwt" {
  name                    = "${var.project}/${var.environment}/jwt"
  recovery_window_in_days = 30
}

resource "aws_secretsmanager_secret_version" "jwt" {
  secret_id     = aws_secretsmanager_secret.jwt.id
  secret_string = jsonencode({
    secret_key = var.jwt_secret_key
  })
}

# Rotation configuration for database password
resource "aws_secretsmanager_secret_rotation" "database" {
  secret_id           = aws_secretsmanager_secret.database.id
  rotation_lambda_arn = aws_lambda_function.rotate_secret.arn

  rotation_rules {
    automatically_after_days = 30
  }
}
```

### 11.3 Network Security

```yaml
# k8s/network-policies.yaml

# Default deny all ingress
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: speakeasy-prod
spec:
  podSelector: {}
  policyTypes:
    - Ingress
---
# Allow API pods to receive traffic from Kong
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-from-kong
  namespace: speakeasy-prod
spec:
  podSelector:
    matchLabels:
      app: api
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              name: kong
          podSelector:
            matchLabels:
              app: kong
      ports:
        - protocol: TCP
          port: 8000
---
# Allow worker pods to connect to databases
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-worker-egress
  namespace: speakeasy-prod
spec:
  podSelector:
    matchLabels:
      app: worker
  policyTypes:
    - Egress
  egress:
    # Allow DNS
    - to:
        - namespaceSelector: {}
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - protocol: UDP
          port: 53
    # Allow PostgreSQL
    - to:
        - ipBlock:
            cidr: 10.0.21.0/24  # DB subnet
      ports:
        - protocol: TCP
          port: 5432
    # Allow Redis
    - to:
        - ipBlock:
            cidr: 10.0.21.0/24
      ports:
        - protocol: TCP
          port: 6379
    # Allow external AI APIs
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0
            except:
              - 10.0.0.0/8
              - 172.16.0.0/12
              - 192.168.0.0/16
      ports:
        - protocol: TCP
          port: 443
```

---

## 12. Auto-Scaling

### 12.1 EKS Cluster Autoscaler

```yaml
# k8s/cluster-autoscaler.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cluster-autoscaler
  namespace: kube-system
spec:
  replicas: 1
  selector:
    matchLabels:
      app: cluster-autoscaler
  template:
    metadata:
      labels:
        app: cluster-autoscaler
    spec:
      serviceAccountName: cluster-autoscaler
      containers:
        - name: cluster-autoscaler
          image: registry.k8s.io/autoscaling/cluster-autoscaler:v1.29.0
          command:
            - ./cluster-autoscaler
            - --v=4
            - --stderrthreshold=info
            - --cloud-provider=aws
            - --skip-nodes-with-local-storage=false
            - --expander=least-waste
            - --node-group-auto-discovery=asg:tag=k8s.io/cluster-autoscaler/enabled,k8s.io/cluster-autoscaler/speakeasy-prod
            - --balance-similar-node-groups
            - --scale-down-enabled=true
            - --scale-down-delay-after-add=10m
            - --scale-down-unneeded-time=10m
          resources:
            limits:
              cpu: 100m
              memory: 600Mi
            requests:
              cpu: 100m
              memory: 600Mi
```

### 12.2 KEDA for Event-Driven Scaling

```yaml
# k8s/keda/worker-scaledobject.yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: worker-scaler
  namespace: speakeasy-prod
spec:
  scaleTargetRef:
    name: worker
  pollingInterval: 15
  cooldownPeriod: 300
  minReplicaCount: 2
  maxReplicaCount: 20
  triggers:
    - type: redis
      metadata:
        address: redis-master.speakeasy-prod.svc.cluster.local:6379
        listName: arq:queue
        listLength: "10"
        activationListLength: "5"
      authenticationRef:
        name: redis-auth
---
apiVersion: keda.sh/v1alpha1
kind: TriggerAuthentication
metadata:
  name: redis-auth
  namespace: speakeasy-prod
spec:
  secretTargetRef:
    - parameter: password
      name: redis-credentials
      key: password
```

---

## 13. Disaster Recovery

### 13.1 DR Strategy

```yaml
# Disaster Recovery Plan

RPO (Recovery Point Objective): 1 hour
RTO (Recovery Time Objective): 4 hours

Backup Strategy:
  Database:
    - Automated daily backups (30 day retention)
    - Point-in-time recovery enabled
    - Cross-region replication to ap-southeast-1
    - Weekly backup verification

  Redis:
    - Daily snapshots (7 day retention)
    - Cross-region replication enabled

  S3:
    - Cross-region replication enabled
    - Versioning enabled
    - Lifecycle policies for cost optimization

DR Scenarios:

1. Single AZ Failure:
   - Automatic failover via Multi-AZ deployments
   - RDS automatic failover (< 60 seconds)
   - ALB health checks route traffic away
   - No manual intervention required
   - RTO: < 5 minutes

2. Region Failure:
   - Activate DR region (ap-southeast-1)
   - Restore database from cross-region backup
   - Update DNS (Route 53 failover)
   - Deploy application to DR EKS cluster
   - RTO: 2-4 hours

3. Data Corruption:
   - Point-in-time database recovery
   - Restore S3 objects from versions
   - RTO: 1-2 hours depending on data volume

4. Security Breach:
   - Rotate all secrets immediately
   - Revoke compromised credentials
   - Restore from known-good backup
   - Forensic analysis
```

### 13.2 DR Runbook

```bash
#!/bin/bash
# scripts/dr-failover.sh

# Disaster Recovery Failover Script
# Run this when primary region (ap-south-1) is unavailable

set -e

PRIMARY_REGION="ap-south-1"
DR_REGION="ap-southeast-1"
CLUSTER_NAME="speakeasy-dr"

echo "Starting DR failover to ${DR_REGION}..."

# Step 1: Verify DR region resources
echo "Verifying DR region resources..."
aws rds describe-db-instances \
    --region $DR_REGION \
    --db-instance-identifier speakeasy-db-dr

# Step 2: Promote read replica to primary
echo "Promoting RDS read replica..."
aws rds promote-read-replica \
    --db-instance-identifier speakeasy-db-dr \
    --region $DR_REGION

# Wait for promotion
aws rds wait db-instance-available \
    --db-instance-identifier speakeasy-db-dr \
    --region $DR_REGION

# Step 3: Update EKS config
echo "Updating kubeconfig for DR cluster..."
aws eks update-kubeconfig \
    --name $CLUSTER_NAME \
    --region $DR_REGION

# Step 4: Update secrets with new database endpoint
echo "Updating database endpoint in secrets..."
DB_ENDPOINT=$(aws rds describe-db-instances \
    --db-instance-identifier speakeasy-db-dr \
    --region $DR_REGION \
    --query 'DBInstances[0].Endpoint.Address' \
    --output text)

# Update secret in DR region
aws secretsmanager update-secret \
    --secret-id speakeasy/prod/database \
    --region $DR_REGION \
    --secret-string "{\"url\":\"postgresql://user:pass@${DB_ENDPOINT}:5432/speakeasy\"}"

# Step 5: Scale up DR deployments
echo "Scaling up DR deployments..."
kubectl scale deployment api --replicas=10 -n speakeasy-prod
kubectl scale deployment worker --replicas=5 -n speakeasy-prod
kubectl scale deployment websocket --replicas=5 -n speakeasy-prod

# Step 6: Update Route 53 to point to DR
echo "Updating DNS records..."
aws route53 change-resource-record-sets \
    --hosted-zone-id Z1234567890 \
    --change-batch '{
        "Changes": [{
            "Action": "UPSERT",
            "ResourceRecordSet": {
                "Name": "api.speakeasy.app",
                "Type": "A",
                "AliasTarget": {
                    "HostedZoneId": "DR_ALB_ZONE_ID",
                    "DNSName": "dr-alb.ap-southeast-1.elb.amazonaws.com",
                    "EvaluateTargetHealth": true
                }
            }
        }]
    }'

# Step 7: Verify services
echo "Running health checks..."
sleep 60
curl -f https://api.speakeasy.app/health || exit 1

echo "DR failover complete!"
echo "Don't forget to:"
echo "  1. Notify stakeholders"
echo "  2. Update status page"
echo "  3. Begin root cause analysis for primary region"
```

---

## 14. Environment Management

### 14.1 Environment Configuration

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    ENVIRONMENT MATRIX                                            │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

Environment │ Purpose           │ EKS Cluster      │ Database        │ Branch
────────────┼───────────────────┼──────────────────┼─────────────────┼─────────────
Development │ Local development │ N/A (Docker)     │ Local Postgres  │ feature/*
Staging     │ Integration tests │ speakeasy-staging│ RDS t3.medium   │ develop
Production  │ Live users        │ speakeasy-prod   │ RDS r6g.large   │ main

────────────────────────────────────────────────────────────────────────────────────────────────────

Resource Comparison:

                    │ Development  │ Staging      │ Production
────────────────────┼──────────────┼──────────────┼──────────────
API Replicas        │ 1            │ 2            │ 5-50 (HPA)
Worker Replicas     │ 1            │ 1            │ 3-20 (KEDA)
Database            │ Local        │ t3.medium    │ r6g.large
Redis               │ Local        │ t3.micro     │ r6g.large
AI Providers        │ Mock/Dev     │ Real (quota) │ Real (full)
```

### 14.2 Environment Variables

```yaml
# config/environments/production.yaml
environment: production
debug: false
log_level: INFO

database:
  pool_size: 20
  max_overflow: 10
  pool_timeout: 30
  pool_recycle: 1800

redis:
  max_connections: 100
  socket_timeout: 5
  socket_connect_timeout: 5

api:
  workers: 4
  timeout: 60
  graceful_timeout: 30

ai:
  stt_provider: deepgram
  llm_provider: openai
  tts_provider: elevenlabs
  timeout: 30
  max_retries: 3

rate_limiting:
  enabled: true
  requests_per_minute: 100
  requests_per_hour: 5000

features:
  premium_features: true
  beta_features: false
```

---

## 15. Mobile App Deployment

### 15.1 Android Deployment

```yaml
# Android Release Process

1. Build Configuration:
   - Keystore: Stored in GitHub Secrets
   - Build number: Auto-incremented
   - Version: Semantic versioning

2. Release Tracks:
   Internal Testing → Closed Testing → Open Testing → Production

3. Release Checklist:
   □ All tests passing
   □ Build successfully signed
   □ Screenshots updated
   □ Release notes prepared
   □ Privacy policy up to date
   □ Age rating confirmed

4. Automatic Deployment:
   - Internal: Every push to develop
   - Production: Manual approval after main merge
```

### 15.2 iOS Deployment

```yaml
# iOS Release Process

1. Build Configuration:
   - Certificates: Managed via App Store Connect API
   - Provisioning: Automatic via Xcode Cloud or GitHub Actions

2. Release Tracks:
   TestFlight Internal → TestFlight External → App Store

3. App Store Requirements:
   □ App Icon (all sizes)
   □ Screenshots (all device sizes)
   □ App Preview videos (optional)
   □ Privacy nutrition labels
   □ App description (localized)
   □ Keywords optimized

4. Review Guidelines:
   - Ensure compliance with App Store Review Guidelines
   - Provide demo account for review
   - Address previous rejection reasons
```

### 15.3 Over-the-Air Updates

```dart
// mobile/lib/services/update_service.dart

import 'package:shorebird_code_push/shorebird_code_push.dart';

class UpdateService {
  final ShorebirdCodePush _codePush = ShorebirdCodePush();

  Future<void> checkForUpdate() async {
    final isUpdateAvailable = await _codePush.isNewPatchAvailableForDownload();

    if (isUpdateAvailable) {
      // Download patch in background
      await _codePush.downloadUpdateIfAvailable();

      // Apply on next restart or show prompt
      final shouldRestart = await _showUpdateDialog();
      if (shouldRestart) {
        // Restart app to apply update
      }
    }
  }
}
```

---

## 16. Infrastructure as Code

### 16.1 Terraform Project Structure

```
infrastructure/
├── terraform/
│   ├── environments/
│   │   ├── staging/
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   ├── outputs.tf
│   │   │   └── terraform.tfvars
│   │   └── production/
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       ├── outputs.tf
│   │       └── terraform.tfvars
│   ├── modules/
│   │   ├── vpc/
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   └── outputs.tf
│   │   ├── eks/
│   │   ├── rds/
│   │   ├── elasticache/
│   │   ├── s3/
│   │   ├── cloudfront/
│   │   ├── waf/
│   │   ├── secrets/
│   │   └── monitoring/
│   └── backend.tf
├── kubernetes/
│   ├── base/
│   │   ├── namespace.yaml
│   │   ├── configmap.yaml
│   │   ├── secrets.yaml
│   │   └── kustomization.yaml
│   ├── overlays/
│   │   ├── staging/
│   │   │   ├── kustomization.yaml
│   │   │   └── patches/
│   │   └── production/
│   │       ├── kustomization.yaml
│   │       └── patches/
│   └── apps/
│       ├── api/
│       ├── worker/
│       ├── websocket/
│       └── kong/
└── scripts/
    ├── setup-cluster.sh
    ├── deploy.sh
    └── rollback.sh
```

### 16.2 Main Terraform Configuration

```hcl
# terraform/environments/production/main.tf

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.11"
    }
  }

  backend "s3" {
    bucket         = "speakeasy-terraform-state"
    key            = "production/terraform.tfstate"
    region         = "ap-south-1"
    encrypt        = true
    dynamodb_table = "speakeasy-terraform-locks"
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "speakeasy"
      Environment = "production"
      ManagedBy   = "terraform"
    }
  }
}

# VPC
module "vpc" {
  source = "../../modules/vpc"

  project     = var.project
  environment = var.environment
  vpc_cidr    = var.vpc_cidr
  azs         = var.availability_zones
}

# EKS
module "eks" {
  source = "../../modules/eks"

  project             = var.project
  environment         = var.environment
  vpc_id              = module.vpc.vpc_id
  private_subnet_ids  = module.vpc.private_subnet_ids
  kubernetes_version  = var.kubernetes_version
  node_instance_types = var.node_instance_types
  node_desired_size   = var.node_desired_size
  node_min_size       = var.node_min_size
  node_max_size       = var.node_max_size
}

# RDS
module "rds" {
  source = "../../modules/rds"

  project              = var.project
  environment          = var.environment
  vpc_id               = module.vpc.vpc_id
  private_subnet_ids   = module.vpc.private_db_subnet_ids
  eks_security_group_id = module.eks.node_security_group_id
  instance_class       = var.rds_instance_class
  allocated_storage    = var.rds_allocated_storage
  database_name        = var.database_name
  master_username      = var.database_username
  master_password      = var.database_password
}

# ElastiCache
module "elasticache" {
  source = "../../modules/elasticache"

  project              = var.project
  environment          = var.environment
  vpc_id               = module.vpc.vpc_id
  private_subnet_ids   = module.vpc.private_db_subnet_ids
  eks_security_group_id = module.eks.node_security_group_id
  node_type            = var.redis_node_type
}

# S3 Buckets
module "s3" {
  source = "../../modules/s3"

  project     = var.project
  environment = var.environment
}

# CloudFront
module "cloudfront" {
  source = "../../modules/cloudfront"

  project            = var.project
  environment        = var.environment
  domain_name        = var.domain_name
  acm_certificate_arn = var.acm_certificate_arn
  s3_static_bucket   = module.s3.static_bucket
  s3_audio_bucket    = module.s3.audio_bucket
  alb_dns_name       = module.eks.alb_dns_name
  waf_acl_arn        = module.waf.acl_arn
}

# WAF
module "waf" {
  source = "../../modules/waf"

  project     = var.project
  environment = var.environment
}

# Secrets
module "secrets" {
  source = "../../modules/secrets"

  project          = var.project
  environment      = var.environment
  db_host          = module.rds.endpoint
  db_name          = var.database_name
  db_username      = var.database_username
  db_password      = var.database_password
  redis_host       = module.elasticache.primary_endpoint
  openai_api_key   = var.openai_api_key
  deepgram_api_key = var.deepgram_api_key
  elevenlabs_api_key = var.elevenlabs_api_key
}
```

---

## 17. Cost Optimization

### 17.1 Cost Breakdown (Estimated Monthly)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    MONTHLY COST ESTIMATE                                         │
│                                    (10,000 Daily Active Users)                                  │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘

Service                          │ Configuration              │ Monthly Cost (USD)
─────────────────────────────────┼────────────────────────────┼────────────────────
EKS Cluster                      │ 1 cluster                  │ $73
EC2 (Worker Nodes)               │ 5x t3.large (avg)          │ $300
RDS PostgreSQL                   │ db.r6g.large Multi-AZ      │ $380
RDS Storage                      │ 200GB gp3                  │ $40
ElastiCache Redis                │ cache.r6g.large x2         │ $300
S3 Storage                       │ 500GB + requests           │ $50
CloudFront                       │ 5TB transfer               │ $85
ALB                              │ 1 ALB + LCU                │ $50
Route 53                         │ Hosted zone + queries      │ $5
WAF                              │ WebACL + rules             │ $30
Secrets Manager                  │ 10 secrets                 │ $5
CloudWatch                       │ Logs + metrics             │ $100
─────────────────────────────────┼────────────────────────────┼────────────────────
AWS Infrastructure Total         │                            │ ~$1,420

AI Services (Variable):
─────────────────────────────────┼────────────────────────────┼────────────────────
Deepgram (STT)                   │ ~50,000 min/month          │ $175
OpenAI GPT-4o                    │ ~5M tokens/month           │ $75
ElevenLabs (TTS)                 │ ~100,000 chars/month       │ $22
─────────────────────────────────┼────────────────────────────┼────────────────────
AI Services Total                │                            │ ~$272

─────────────────────────────────────────────────────────────────────────────────────────────────────
GRAND TOTAL (Estimated)          │                            │ ~$1,700/month
─────────────────────────────────────────────────────────────────────────────────────────────────────

Cost scales with usage:
- 1,000 DAU: ~$800/month
- 10,000 DAU: ~$1,700/month
- 100,000 DAU: ~$8,000/month
```

### 17.2 Cost Optimization Strategies

```yaml
# Cost Optimization Measures

1. Reserved Instances:
   - RDS: 1-year reserved (40% savings)
   - EC2: Savings Plans (30% savings)

2. Spot Instances:
   - Use spot instances for worker nodes (60-90% savings)
   - Only for non-critical, interruptible workloads

3. Right-Sizing:
   - Monitor and adjust instance sizes monthly
   - Use AWS Compute Optimizer recommendations

4. Auto-Scaling:
   - Scale down during off-peak hours
   - Scheduled scaling for predictable patterns

5. S3 Lifecycle Policies:
   - Move old audio files to Glacier after 90 days
   - Delete temporary files after 7 days

6. AI Provider Optimization:
   - Cache common AI responses
   - Batch STT requests where possible
   - Use cheaper models for simple tasks

7. Database Optimization:
   - Use read replicas for read-heavy queries
   - Implement connection pooling
   - Archive old conversation data
```

---

## 18. Deployment Checklist

### 18.1 Pre-Deployment Checklist

```markdown
# Pre-Deployment Checklist

## Infrastructure
- [ ] VPC and subnets created
- [ ] EKS cluster provisioned
- [ ] RDS instance running
- [ ] ElastiCache cluster running
- [ ] S3 buckets created with correct policies
- [ ] CloudFront distribution configured
- [ ] SSL certificates issued (ACM)
- [ ] WAF rules configured
- [ ] DNS records created in Route 53

## Security
- [ ] All secrets stored in Secrets Manager
- [ ] IAM roles and policies configured
- [ ] Network policies applied
- [ ] Security groups reviewed
- [ ] WAF rules tested
- [ ] Encryption at rest enabled
- [ ] Encryption in transit enabled

## Monitoring
- [ ] Prometheus deployed
- [ ] Grafana dashboards created
- [ ] Alerting rules configured
- [ ] Sentry project created
- [ ] Log aggregation configured
- [ ] PagerDuty integration tested

## CI/CD
- [ ] GitHub Actions workflows tested
- [ ] Docker images building successfully
- [ ] ECR repositories created
- [ ] Deployment scripts tested
- [ ] Rollback procedure documented

## Database
- [ ] Schema migrations applied
- [ ] Indexes created
- [ ] Backup schedule configured
- [ ] Replication verified
- [ ] Connection pooling configured

## Application
- [ ] All environment variables set
- [ ] Health endpoints working
- [ ] API documentation generated
- [ ] Rate limiting configured
- [ ] CORS settings verified

## Testing
- [ ] Integration tests passing
- [ ] Load tests completed
- [ ] Security scan clean
- [ ] Performance benchmarks met
```

### 18.2 Go-Live Checklist

```markdown
# Go-Live Day Checklist

## 1 Hour Before
- [ ] Team on standby
- [ ] Communication channels open
- [ ] Monitoring dashboards open
- [ ] Rollback plan reviewed

## Deployment
- [ ] Deploy to production
- [ ] Verify deployment succeeded
- [ ] Check pod health
- [ ] Verify database connectivity
- [ ] Check external service connectivity

## Verification
- [ ] Run smoke tests
- [ ] Test user registration
- [ ] Test login flow
- [ ] Test conversation flow
- [ ] Verify WebSocket connections
- [ ] Check AI service responses
- [ ] Verify payment processing

## Post-Deployment
- [ ] Monitor error rates
- [ ] Monitor latency
- [ ] Check for alerts
- [ ] Review logs for errors
- [ ] Verify auto-scaling working

## Sign-Off
- [ ] Engineering sign-off
- [ ] QA sign-off
- [ ] Product sign-off
- [ ] Update status page
- [ ] Send launch announcement
```

---

## Summary

This document covers the complete production deployment strategy:

| Area | Key Components |
|------|----------------|
| **Infrastructure** | AWS VPC, EKS, RDS, ElastiCache, S3, CloudFront |
| **Orchestration** | Kubernetes with HPA, KEDA, Cluster Autoscaler |
| **CI/CD** | GitHub Actions, Docker, ECR, automated deployments |
| **Security** | WAF, Secrets Manager, Network Policies, encryption |
| **Monitoring** | Prometheus, Grafana, Loki, Jaeger, Sentry |
| **DR** | Multi-AZ, cross-region backups, failover runbooks |
| **Mobile** | App Store, Play Store, OTA updates |
| **IaC** | Terraform modules, Kustomize overlays |

The infrastructure is designed for:
- **High Availability**: Multi-AZ deployments, automatic failover
- **Scalability**: Auto-scaling from 0 to millions of users
- **Security**: Defense in depth, encryption everywhere
- **Observability**: Complete visibility into system health
- **Cost Efficiency**: Pay for what you use, optimization strategies
