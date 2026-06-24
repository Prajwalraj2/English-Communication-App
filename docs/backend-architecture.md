# Backend Architecture - Complete Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026
> **Status**: Technical Specification

---

## Table of Contents

1. [Libraries & Dependencies](#1-libraries--dependencies)
2. [Project Folder Structure](#2-project-folder-structure)
3. [File Purposes & Responsibilities](#3-file-purposes--responsibilities)
4. [API Routes - Complete Reference](#4-api-routes---complete-reference)
5. [Database Schema](#5-database-schema)
6. [Request-Response Flow](#6-request-response-flow)
7. [WebSocket Architecture](#7-websocket-architecture)
8. [AI Service Integration](#8-ai-service-integration)
9. [Background Tasks](#9-background-tasks)
10. [Security Implementation](#10-security-implementation)
11. [Error Handling](#11-error-handling)
12. [Logging & Monitoring](#12-logging--monitoring)
13. [Testing Strategy](#13-testing-strategy)
14. [Production Best Practices](#14-production-best-practices)

---

## 1. Libraries & Dependencies

### 1.1 Core Framework

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `fastapi` | 0.111.x | Web framework | Main application framework, routing, dependency injection |
| `uvicorn` | 0.30.x | ASGI server | Production server with async support |
| `pydantic` | 2.x | Data validation | Request/response schemas, settings management |
| `pydantic-settings` | 2.x | Configuration | Environment-based configuration management |
| `python-multipart` | 0.0.9 | Form data | File uploads, multipart form handling |
| `starlette` | 0.37.x | ASGI toolkit | WebSocket support, middleware (comes with FastAPI) |

### 1.2 Database & ORM

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `sqlalchemy` | 2.x | ORM | Database models, relationships, queries |
| `asyncpg` | 0.29.x | PostgreSQL driver | Async PostgreSQL connection |
| `alembic` | 1.13.x | Migrations | Database schema versioning and migrations |
| `greenlet` | 3.x | Async support | Required for SQLAlchemy async |

### 1.3 Caching & Message Queue

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `redis` | 5.x | Redis client | Caching, sessions, pub/sub |
| `arq` | 0.26.x | Task queue | Background job processing |
| `hiredis` | 2.x | Redis parser | Faster Redis response parsing |

### 1.4 Authentication & Security

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `python-jose[cryptography]` | 3.3.x | JWT | Token generation and validation |
| `passlib[bcrypt]` | 1.7.x | Password hashing | Secure password storage |
| `bcrypt` | 4.x | Hashing algorithm | Password hashing backend |

### 1.5 AI & ML Integration

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `langchain` | 0.2.x | LLM framework | LLM integrations, chains |
| `langchain-openai` | 0.1.x | OpenAI integration | GPT-4o integration |
| `langchain-anthropic` | 0.1.x | Anthropic integration | Claude integration |
| `langgraph` | 0.1.x | State machines | Conversation flow orchestration |
| `openai` | 1.x | OpenAI SDK | Direct OpenAI API access |
| `anthropic` | 0.28.x | Anthropic SDK | Direct Claude API access |
| `deepgram-sdk` | 3.x | STT | Speech-to-text transcription |
| `elevenlabs` | 1.x | TTS | Text-to-speech synthesis |
| `azure-cognitiveservices-speech` | 1.x | Pronunciation | Pronunciation assessment |

### 1.6 HTTP & Networking

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `httpx` | 0.27.x | HTTP client | Async HTTP requests to external services |
| `aiohttp` | 3.9.x | Async HTTP | WebSocket client for external services |
| `websockets` | 12.x | WebSocket | WebSocket protocol support |
| `tenacity` | 8.x | Retry logic | Automatic retries with backoff |

### 1.7 Cloud & Storage

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `boto3` | 1.34.x | AWS SDK | S3 file storage |
| `aioboto3` | 12.x | Async AWS SDK | Async S3 operations |

### 1.8 Observability

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `structlog` | 24.x | Logging | Structured JSON logging |
| `sentry-sdk[fastapi]` | 2.x | Error tracking | Exception monitoring |
| `prometheus-client` | 0.20.x | Metrics | Application metrics |
| `opentelemetry-api` | 1.x | Tracing | Distributed tracing |
| `opentelemetry-sdk` | 1.x | Tracing SDK | Tracing implementation |

### 1.9 Utilities

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `python-dateutil` | 2.9.x | Date utilities | Date parsing and manipulation |
| `pytz` | 2024.x | Timezone | Timezone handling |
| `orjson` | 3.x | JSON | Fast JSON serialization |
| `email-validator` | 2.x | Validation | Email format validation |
| `phonenumbers` | 8.x | Phone validation | Phone number validation |
| `nanoid` | 2.x | ID generation | Short unique IDs |

### 1.10 Development & Testing

| Library | Version | Purpose | Usage |
|---------|---------|---------|-------|
| `pytest` | 8.x | Testing | Test framework |
| `pytest-asyncio` | 0.23.x | Async testing | Async test support |
| `pytest-cov` | 5.x | Coverage | Code coverage |
| `httpx` | 0.27.x | Test client | API testing |
| `factory-boy` | 3.x | Fixtures | Test data factories |
| `faker` | 25.x | Fake data | Generate fake test data |
| `ruff` | 0.4.x | Linting | Code linting and formatting |
| `mypy` | 1.10.x | Type checking | Static type analysis |
| `pre-commit` | 3.x | Git hooks | Pre-commit checks |

### 1.11 Complete requirements.txt

```text
# Core Framework
fastapi==0.111.0
uvicorn[standard]==0.30.1
pydantic==2.7.4
pydantic-settings==2.3.3
python-multipart==0.0.9

# Database
sqlalchemy[asyncio]==2.0.30
asyncpg==0.29.0
alembic==1.13.1
greenlet==3.0.3

# Cache & Queue
redis==5.0.4
arq==0.26.0
hiredis==2.3.2

# Auth & Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.1.3

# AI/ML
langchain==0.2.5
langchain-openai==0.1.8
langchain-anthropic==0.1.15
langgraph==0.1.1
openai==1.35.3
anthropic==0.28.0
deepgram-sdk==3.2.7
elevenlabs==1.2.2
azure-cognitiveservices-speech==1.37.0

# HTTP & Networking
httpx==0.27.0
aiohttp==3.9.5
websockets==12.0
tenacity==8.3.0

# Cloud & Storage
boto3==1.34.128
aioboto3==12.4.0

# Observability
structlog==24.2.0
sentry-sdk[fastapi]==2.5.1
prometheus-client==0.20.0
opentelemetry-api==1.25.0
opentelemetry-sdk==1.25.0
opentelemetry-instrumentation-fastapi==0.46b0

# Utilities
python-dateutil==2.9.0
pytz==2024.1
orjson==3.10.3
email-validator==2.1.1
phonenumbers==8.13.37
nanoid==2.0.0

# Dev & Testing
pytest==8.2.2
pytest-asyncio==0.23.7
pytest-cov==5.0.0
factory-boy==3.3.0
faker==25.8.0
ruff==0.4.8
mypy==1.10.0
pre-commit==3.7.1
```

---

## 2. Project Folder Structure

```
backend/
│
├── app/                              # Main application package
│   │
│   ├── __init__.py                   # Package initialization
│   ├── main.py                       # FastAPI application entry point
│   ├── dependencies.py               # Global dependency injection
│   │
│   ├── core/                         # Core application components
│   │   ├── __init__.py
│   │   ├── config.py                 # Application configuration (env vars)
│   │   ├── security.py               # JWT, password hashing, auth utilities
│   │   ├── exceptions.py             # Custom exception classes
│   │   ├── constants.py              # Application constants
│   │   └── events.py                 # Startup/shutdown event handlers
│   │
│   ├── api/                          # API layer (routes/endpoints)
│   │   ├── __init__.py
│   │   ├── router.py                 # Main API router (combines all)
│   │   ├── deps.py                   # API-specific dependencies
│   │   │
│   │   └── v1/                       # API version 1
│   │       ├── __init__.py
│   │       ├── router.py             # V1 router combining all modules
│   │       │
│   │       ├── auth/                 # Authentication endpoints
│   │       │   ├── __init__.py
│   │       │   ├── router.py         # Auth routes
│   │       │   ├── schemas.py        # Auth request/response schemas
│   │       │   └── service.py        # Auth business logic
│   │       │
│   │       ├── users/                # User management endpoints
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── conversations/        # Conversation endpoints
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── content/              # Content (topics, scenarios)
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── progress/             # Progress & analytics
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── gamification/         # XP, achievements, leaderboard
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── payments/             # Subscription & payments
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       ├── notifications/        # Push notifications
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   ├── schemas.py
│   │       │   └── service.py
│   │       │
│   │       └── admin/                # Admin endpoints
│   │           ├── __init__.py
│   │           ├── router.py
│   │           ├── schemas.py
│   │           └── service.py
│   │
│   ├── websocket/                    # WebSocket handlers
│   │   ├── __init__.py
│   │   ├── manager.py                # Connection manager
│   │   ├── handlers.py               # WebSocket event handlers
│   │   ├── conversation_ws.py        # Real-time conversation handler
│   │   └── events.py                 # WebSocket event definitions
│   │
│   ├── db/                           # Database layer
│   │   ├── __init__.py
│   │   ├── session.py                # Database session management
│   │   ├── base.py                   # SQLAlchemy base model
│   │   │
│   │   ├── models/                   # SQLAlchemy models
│   │   │   ├── __init__.py           # Export all models
│   │   │   ├── user.py               # User, Profile, Preferences
│   │   │   ├── subscription.py       # Subscription, Payment
│   │   │   ├── content.py            # Topic, Scenario, Lesson
│   │   │   ├── conversation.py       # Conversation, Message, Feedback
│   │   │   ├── progress.py           # UserProgress, DailyStats
│   │   │   ├── gamification.py       # Achievement, XP, Leaderboard
│   │   │   └── notification.py       # Notification, DeviceToken
│   │   │
│   │   └── repositories/             # Data access layer
│   │       ├── __init__.py
│   │       ├── base.py               # Base repository class
│   │       ├── user_repository.py
│   │       ├── conversation_repository.py
│   │       ├── content_repository.py
│   │       ├── progress_repository.py
│   │       └── gamification_repository.py
│   │
│   ├── schemas/                      # Shared Pydantic schemas
│   │   ├── __init__.py
│   │   ├── base.py                   # Base schema classes
│   │   ├── pagination.py             # Pagination schemas
│   │   ├── common.py                 # Common shared schemas
│   │   └── responses.py              # Standard response schemas
│   │
│   ├── services/                     # Business logic services
│   │   ├── __init__.py
│   │   ├── user_service.py           # User business logic
│   │   ├── conversation_service.py   # Conversation management
│   │   ├── content_service.py        # Content management
│   │   ├── progress_service.py       # Progress tracking
│   │   ├── gamification_service.py   # XP, achievements logic
│   │   ├── payment_service.py        # Payment processing
│   │   └── notification_service.py   # Notification sending
│   │
│   ├── ai/                           # AI service integrations
│   │   ├── __init__.py
│   │   │
│   │   ├── interfaces/               # Abstract interfaces
│   │   │   ├── __init__.py
│   │   │   ├── stt_interface.py      # STT abstract class
│   │   │   ├── llm_interface.py      # LLM abstract class
│   │   │   ├── tts_interface.py      # TTS abstract class
│   │   │   └── assessment_interface.py
│   │   │
│   │   ├── providers/                # Provider implementations
│   │   │   ├── __init__.py
│   │   │   │
│   │   │   ├── stt/                  # STT providers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── deepgram_stt.py
│   │   │   │   ├── whisper_stt.py
│   │   │   │   └── azure_stt.py
│   │   │   │
│   │   │   ├── llm/                  # LLM providers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── openai_llm.py
│   │   │   │   ├── anthropic_llm.py
│   │   │   │   └── azure_openai_llm.py
│   │   │   │
│   │   │   ├── tts/                  # TTS providers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── elevenlabs_tts.py
│   │   │   │   ├── azure_tts.py
│   │   │   │   └── google_tts.py
│   │   │   │
│   │   │   └── assessment/           # Assessment providers
│   │   │       ├── __init__.py
│   │   │       ├── pronunciation_assessor.py
│   │   │       ├── grammar_checker.py
│   │   │       ├── fluency_analyzer.py
│   │   │       └── vocabulary_scorer.py
│   │   │
│   │   ├── orchestration/            # LangGraph conversation flow
│   │   │   ├── __init__.py
│   │   │   ├── conversation_graph.py # Main conversation state machine
│   │   │   ├── states.py             # State definitions
│   │   │   ├── nodes.py              # Graph nodes (actions)
│   │   │   ├── prompts.py            # System prompts
│   │   │   └── memory.py             # Conversation memory management
│   │   │
│   │   └── factory.py                # AI service factory (provider selection)
│   │
│   ├── cache/                        # Caching layer
│   │   ├── __init__.py
│   │   ├── redis_client.py           # Redis connection management
│   │   ├── cache_keys.py             # Cache key definitions
│   │   └── cache_service.py          # Caching operations
│   │
│   ├── tasks/                        # Background tasks
│   │   ├── __init__.py
│   │   ├── worker.py                 # ARQ worker configuration
│   │   ├── feedback_tasks.py         # Async feedback generation
│   │   ├── analytics_tasks.py        # Analytics processing
│   │   ├── notification_tasks.py     # Async notification sending
│   │   └── cleanup_tasks.py          # Periodic cleanup jobs
│   │
│   ├── integrations/                 # External service integrations
│   │   ├── __init__.py
│   │   ├── razorpay.py               # Razorpay payment gateway
│   │   ├── stripe.py                 # Stripe payment gateway
│   │   ├── firebase.py               # FCM push notifications
│   │   ├── ses.py                    # AWS SES email
│   │   └── s3.py                     # AWS S3 file storage
│   │
│   ├── middleware/                   # Custom middleware
│   │   ├── __init__.py
│   │   ├── logging.py                # Request/response logging
│   │   ├── rate_limit.py             # Rate limiting
│   │   ├── cors.py                   # CORS configuration
│   │   └── metrics.py                # Prometheus metrics
│   │
│   └── utils/                        # Utility functions
│       ├── __init__.py
│       ├── validators.py             # Custom validators
│       ├── formatters.py             # Data formatters
│       ├── audio.py                  # Audio processing utilities
│       ├── time_utils.py             # Time/timezone utilities
│       └── id_generator.py           # ID generation utilities
│
├── alembic/                          # Database migrations
│   ├── env.py                        # Alembic environment
│   ├── script.py.mako                # Migration template
│   └── versions/                     # Migration files
│       ├── 001_initial_schema.py
│       ├── 002_add_conversations.py
│       └── ...
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── conftest.py                   # Test fixtures
│   │
│   ├── unit/                         # Unit tests
│   │   ├── __init__.py
│   │   ├── test_services/
│   │   ├── test_repositories/
│   │   └── test_utils/
│   │
│   ├── integration/                  # Integration tests
│   │   ├── __init__.py
│   │   ├── test_api/
│   │   ├── test_websocket/
│   │   └── test_ai/
│   │
│   └── e2e/                          # End-to-end tests
│       ├── __init__.py
│       └── test_conversation_flow.py
│
├── scripts/                          # Utility scripts
│   ├── seed_data.py                  # Seed database with initial data
│   ├── create_admin.py               # Create admin user
│   └── migrate.py                    # Run migrations
│
├── docker/                           # Docker configuration
│   ├── Dockerfile                    # Production Dockerfile
│   ├── Dockerfile.dev                # Development Dockerfile
│   └── docker-compose.yml            # Local development compose
│
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore rules
├── .pre-commit-config.yaml           # Pre-commit hooks config
├── alembic.ini                       # Alembic configuration
├── pyproject.toml                    # Project configuration (ruff, mypy)
├── requirements.txt                  # Production dependencies
├── requirements-dev.txt              # Development dependencies
└── README.md                         # Project documentation
```

---

## 3. File Purposes & Responsibilities

### 3.1 Core Files

| File | Purpose | Key Contents |
|------|---------|--------------|
| `app/main.py` | Application entry point | FastAPI app instance, middleware registration, router inclusion |
| `app/dependencies.py` | Global dependencies | Database session, current user, rate limiter dependencies |
| `app/core/config.py` | Configuration | All environment variables, settings validation |
| `app/core/security.py` | Security utilities | JWT creation/verification, password hashing |
| `app/core/exceptions.py` | Custom exceptions | Application-specific exception classes |
| `app/core/events.py` | Lifecycle events | Startup (DB pool, Redis), shutdown (cleanup) |

### 3.2 Database Layer

| File | Purpose | Key Contents |
|------|---------|--------------|
| `app/db/session.py` | Session management | Async session factory, get_db dependency |
| `app/db/base.py` | Base model | SQLAlchemy declarative base, common columns |
| `app/db/models/*.py` | ORM models | Table definitions, relationships |
| `app/db/repositories/*.py` | Data access | CRUD operations, complex queries |

### 3.3 API Layer

| File | Purpose | Key Contents |
|------|---------|--------------|
| `app/api/router.py` | Main router | Combines all versioned routers |
| `app/api/deps.py` | API dependencies | Auth dependency, pagination |
| `app/api/v1/*/router.py` | Endpoint routes | Route definitions, request handling |
| `app/api/v1/*/schemas.py` | Request/Response | Pydantic models for validation |
| `app/api/v1/*/service.py` | Business logic | Domain logic for endpoints |

### 3.4 AI Layer

| File | Purpose | Key Contents |
|------|---------|--------------|
| `app/ai/interfaces/*.py` | Abstract classes | Provider-agnostic interfaces |
| `app/ai/providers/*/*.py` | Implementations | Specific provider implementations |
| `app/ai/orchestration/conversation_graph.py` | Conversation flow | LangGraph state machine |
| `app/ai/factory.py` | Provider factory | Creates provider instances based on config |

### 3.5 WebSocket Layer

| File | Purpose | Key Contents |
|------|---------|--------------|
| `app/websocket/manager.py` | Connection manager | Active connections, broadcasting |
| `app/websocket/conversation_ws.py` | Conversation handler | Real-time conversation WebSocket |
| `app/websocket/events.py` | Event definitions | WebSocket message types |

---

## 4. API Routes - Complete Reference

### 4.1 Route Overview by Category

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              API ROUTES OVERVIEW                                 │
│                              Base URL: /api/v1                                   │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────┬───────────────────────────────────────────────────────┐
│ Category                │ Routes                                                │
├─────────────────────────┼───────────────────────────────────────────────────────┤
│ Authentication          │ /api/v1/auth/*                                        │
│ Users                   │ /api/v1/users/*                                       │
│ Conversations           │ /api/v1/conversations/*                               │
│ Content                 │ /api/v1/content/*                                     │
│ Progress                │ /api/v1/progress/*                                    │
│ Gamification            │ /api/v1/gamification/*                                │
│ Payments                │ /api/v1/payments/*                                    │
│ Notifications           │ /api/v1/notifications/*                               │
│ Admin                   │ /api/v1/admin/*                                       │
│ Health                  │ /api/v1/health/*                                      │
│ WebSocket               │ /ws/v1/conversation/{session_id}                      │
└─────────────────────────┴───────────────────────────────────────────────────────┘
```

### 4.2 Authentication Routes (`/api/v1/auth`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `POST` | `/auth/register` | Register new user | No |
| `POST` | `/auth/login` | Login with email/password | No |
| `POST` | `/auth/login/phone` | Login with phone OTP | No |
| `POST` | `/auth/login/google` | Login with Google OAuth | No |
| `POST` | `/auth/login/apple` | Login with Apple OAuth | No |
| `POST` | `/auth/refresh` | Refresh access token | No (refresh token) |
| `POST` | `/auth/logout` | Logout (invalidate tokens) | Yes |
| `POST` | `/auth/password/forgot` | Request password reset | No |
| `POST` | `/auth/password/reset` | Reset password with token | No |
| `POST` | `/auth/password/change` | Change password | Yes |
| `POST` | `/auth/otp/send` | Send OTP to phone | No |
| `POST` | `/auth/otp/verify` | Verify OTP | No |
| `POST` | `/auth/email/verify` | Verify email with token | No |
| `POST` | `/auth/email/resend` | Resend verification email | Yes |

### 4.3 User Routes (`/api/v1/users`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/users/me` | Get current user profile | Yes |
| `PATCH` | `/users/me` | Update current user profile | Yes |
| `DELETE` | `/users/me` | Delete account | Yes |
| `GET` | `/users/me/preferences` | Get user preferences | Yes |
| `PATCH` | `/users/me/preferences` | Update preferences | Yes |
| `POST` | `/users/me/avatar` | Upload avatar image | Yes |
| `DELETE` | `/users/me/avatar` | Remove avatar | Yes |
| `GET` | `/users/me/devices` | List registered devices | Yes |
| `DELETE` | `/users/me/devices/{device_id}` | Remove device | Yes |
| `GET` | `/users/{user_id}/public` | Get public profile | Yes |

### 4.4 Conversation Routes (`/api/v1/conversations`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `POST` | `/conversations` | Start new conversation | Yes |
| `GET` | `/conversations` | List user's conversations | Yes |
| `GET` | `/conversations/{id}` | Get conversation details | Yes |
| `PATCH` | `/conversations/{id}` | Update conversation (notes) | Yes |
| `DELETE` | `/conversations/{id}` | Delete conversation | Yes |
| `POST` | `/conversations/{id}/end` | End active conversation | Yes |
| `GET` | `/conversations/{id}/transcript` | Get full transcript | Yes |
| `GET` | `/conversations/{id}/feedback` | Get feedback report | Yes |
| `GET` | `/conversations/{id}/audio/{message_id}` | Get message audio | Yes |
| `POST` | `/conversations/{id}/feedback/regenerate` | Regenerate feedback | Yes |
| `GET` | `/conversations/active` | Get active conversation | Yes |

### 4.5 Content Routes (`/api/v1/content`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/content/topics` | List all topics | Yes |
| `GET` | `/content/topics/{id}` | Get topic details | Yes |
| `GET` | `/content/topics/{id}/scenarios` | Get scenarios for topic | Yes |
| `GET` | `/content/scenarios` | List all scenarios | Yes |
| `GET` | `/content/scenarios/{id}` | Get scenario details | Yes |
| `GET` | `/content/scenarios/{id}/prompts` | Get scenario prompts | Yes |
| `GET` | `/content/lessons` | List lessons | Yes |
| `GET` | `/content/lessons/{id}` | Get lesson details | Yes |
| `GET` | `/content/vocabulary` | Get vocabulary lists | Yes |
| `GET` | `/content/vocabulary/{id}` | Get vocabulary details | Yes |
| `GET` | `/content/daily-challenge` | Get today's challenge | Yes |
| `GET` | `/content/search` | Search content | Yes |

### 4.6 Progress Routes (`/api/v1/progress`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/progress/overview` | Get progress overview | Yes |
| `GET` | `/progress/stats` | Get detailed statistics | Yes |
| `GET` | `/progress/stats/daily` | Get daily stats | Yes |
| `GET` | `/progress/stats/weekly` | Get weekly stats | Yes |
| `GET` | `/progress/stats/monthly` | Get monthly stats | Yes |
| `GET` | `/progress/skills` | Get skill breakdown | Yes |
| `GET` | `/progress/skills/{skill}` | Get specific skill progress | Yes |
| `GET` | `/progress/history` | Get progress history | Yes |
| `GET` | `/progress/report` | Generate progress report | Yes |
| `GET` | `/progress/report/pdf` | Download PDF report | Yes |
| `GET` | `/progress/level` | Get current level info | Yes |
| `GET` | `/progress/milestones` | Get milestones | Yes |

### 4.7 Gamification Routes (`/api/v1/gamification`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/gamification/xp` | Get XP details | Yes |
| `GET` | `/gamification/xp/history` | Get XP history | Yes |
| `GET` | `/gamification/coins` | Get coin balance | Yes |
| `GET` | `/gamification/coins/history` | Get coin history | Yes |
| `GET` | `/gamification/achievements` | List all achievements | Yes |
| `GET` | `/gamification/achievements/earned` | List earned achievements | Yes |
| `GET` | `/gamification/achievements/{id}` | Get achievement details | Yes |
| `POST` | `/gamification/achievements/{id}/claim` | Claim achievement reward | Yes |
| `GET` | `/gamification/streak` | Get streak info | Yes |
| `GET` | `/gamification/leaderboard` | Get leaderboard | Yes |
| `GET` | `/gamification/leaderboard/weekly` | Weekly leaderboard | Yes |
| `GET` | `/gamification/leaderboard/monthly` | Monthly leaderboard | Yes |
| `GET` | `/gamification/leaderboard/friends` | Friends leaderboard | Yes |
| `GET` | `/gamification/rank` | Get user's rank | Yes |
| `GET` | `/gamification/challenges` | Get active challenges | Yes |
| `POST` | `/gamification/challenges/{id}/join` | Join challenge | Yes |

### 4.8 Payment Routes (`/api/v1/payments`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/payments/plans` | List subscription plans | Yes |
| `GET` | `/payments/plans/{id}` | Get plan details | Yes |
| `POST` | `/payments/subscribe` | Create subscription | Yes |
| `GET` | `/payments/subscription` | Get current subscription | Yes |
| `POST` | `/payments/subscription/cancel` | Cancel subscription | Yes |
| `POST` | `/payments/subscription/resume` | Resume subscription | Yes |
| `GET` | `/payments/invoices` | List invoices | Yes |
| `GET` | `/payments/invoices/{id}` | Get invoice details | Yes |
| `GET` | `/payments/invoices/{id}/pdf` | Download invoice PDF | Yes |
| `POST` | `/payments/checkout` | Create checkout session | Yes |
| `POST` | `/payments/webhook/razorpay` | Razorpay webhook | No (signature verified) |
| `POST` | `/payments/webhook/stripe` | Stripe webhook | No (signature verified) |

### 4.9 Notification Routes (`/api/v1/notifications`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/notifications` | List notifications | Yes |
| `GET` | `/notifications/unread` | List unread notifications | Yes |
| `GET` | `/notifications/count` | Get unread count | Yes |
| `PATCH` | `/notifications/{id}/read` | Mark as read | Yes |
| `POST` | `/notifications/read-all` | Mark all as read | Yes |
| `DELETE` | `/notifications/{id}` | Delete notification | Yes |
| `POST` | `/notifications/device` | Register device token | Yes |
| `DELETE` | `/notifications/device/{token}` | Unregister device | Yes |
| `GET` | `/notifications/preferences` | Get notification prefs | Yes |
| `PATCH` | `/notifications/preferences` | Update notification prefs | Yes |

### 4.10 Admin Routes (`/api/v1/admin`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/admin/users` | List all users | Admin |
| `GET` | `/admin/users/{id}` | Get user details | Admin |
| `PATCH` | `/admin/users/{id}` | Update user | Admin |
| `POST` | `/admin/users/{id}/ban` | Ban user | Admin |
| `POST` | `/admin/users/{id}/unban` | Unban user | Admin |
| `GET` | `/admin/content/topics` | List topics (admin) | Admin |
| `POST` | `/admin/content/topics` | Create topic | Admin |
| `PATCH` | `/admin/content/topics/{id}` | Update topic | Admin |
| `DELETE` | `/admin/content/topics/{id}` | Delete topic | Admin |
| `GET` | `/admin/content/scenarios` | List scenarios (admin) | Admin |
| `POST` | `/admin/content/scenarios` | Create scenario | Admin |
| `PATCH` | `/admin/content/scenarios/{id}` | Update scenario | Admin |
| `DELETE` | `/admin/content/scenarios/{id}` | Delete scenario | Admin |
| `GET` | `/admin/analytics/overview` | Get analytics overview | Admin |
| `GET` | `/admin/analytics/users` | User analytics | Admin |
| `GET` | `/admin/analytics/conversations` | Conversation analytics | Admin |
| `GET` | `/admin/analytics/revenue` | Revenue analytics | Admin |

### 4.11 Health Routes (`/api/v1/health`)

| Method | Route | Purpose | Auth Required |
|--------|-------|---------|---------------|
| `GET` | `/health` | Basic health check | No |
| `GET` | `/health/ready` | Readiness check | No |
| `GET` | `/health/live` | Liveness check | No |
| `GET` | `/health/detailed` | Detailed health (DB, Redis, etc.) | Admin |

### 4.12 WebSocket Routes

| Route | Purpose | Auth Required |
|-------|---------|---------------|
| `WS /ws/v1/conversation/{session_id}` | Real-time conversation | Yes (token in query) |

---

## 5. Database Schema

### 5.1 Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          DATABASE SCHEMA OVERVIEW                                │
└─────────────────────────────────────────────────────────────────────────────────┘

                                    ┌──────────────┐
                                    │    users     │
                                    ├──────────────┤
                         ┌─────────►│ id (PK)      │◄─────────┐
                         │          │ email        │          │
                         │          │ phone        │          │
                         │          │ password     │          │
                         │          │ role         │          │
                         │          │ is_active    │          │
                         │          │ created_at   │          │
                         │          └──────┬───────┘          │
                         │                 │                  │
           ┌─────────────┼─────────────────┼──────────────────┼─────────────┐
           │             │                 │                  │             │
           ▼             ▼                 ▼                  ▼             ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │user_profiles│ │subscriptions│ │conversations│ │user_progress│ │achievements │
    ├─────────────┤ ├─────────────┤ ├─────────────┤ ├─────────────┤ │  (earned)   │
    │ user_id(FK) │ │ user_id(FK) │ │ user_id(FK) │ │ user_id(FK) │ ├─────────────┤
    │ name        │ │ plan_id(FK) │ │ topic_id    │ │ skill       │ │ user_id(FK) │
    │ avatar_url  │ │ status      │ │ scenario_id │ │ score       │ │ achieve_id  │
    │ native_lang │ │ starts_at   │ │ transcript  │ │ level       │ │ earned_at   │
    │ level       │ │ ends_at     │ │ feedback    │ │ updated_at  │ └─────────────┘
    └─────────────┘ └─────────────┘ └──────┬──────┘ └─────────────┘
                                           │
                                           ▼
                                    ┌─────────────┐
                                    │conversation │
                                    │  _messages  │
                                    ├─────────────┤
                                    │ conv_id(FK) │
                                    │ role        │
                                    │ content     │
                                    │ audio_url   │
                                    │ timestamp   │
                                    └─────────────┘

    ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
    │   topics    │     │  scenarios  │     │   lessons   │
    ├─────────────┤     ├─────────────┤     ├─────────────┤
    │ id (PK)     │◄────│ topic_id(FK)│     │ id (PK)     │
    │ name        │     │ name        │     │ title       │
    │ description │     │ description │     │ content     │
    │ icon        │     │ difficulty  │     │ level       │
    │ order       │     │ prompts     │     │ order       │
    └─────────────┘     └─────────────┘     └─────────────┘
```

### 5.2 Complete Table Definitions

#### Users & Authentication

```sql
-- Users table (core identity)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20) UNIQUE,
    password_hash VARCHAR(255),

    -- OAuth identifiers
    google_id VARCHAR(255) UNIQUE,
    apple_id VARCHAR(255) UNIQUE,

    -- Account status
    role VARCHAR(20) DEFAULT 'user' CHECK (role IN ('user', 'premium', 'admin')),
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    is_banned BOOLEAN DEFAULT false,
    ban_reason TEXT,

    -- Metadata
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Ensure at least one login method
    CONSTRAINT users_login_method_check CHECK (
        email IS NOT NULL OR phone IS NOT NULL OR
        google_id IS NOT NULL OR apple_id IS NOT NULL
    )
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_google_id ON users(google_id);
CREATE INDEX idx_users_created_at ON users(created_at);

-- User profiles (extended user data)
CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,

    -- Personal info
    full_name VARCHAR(100),
    display_name VARCHAR(50),
    avatar_url TEXT,
    date_of_birth DATE,
    gender VARCHAR(20),

    -- Learning preferences
    native_language VARCHAR(10) DEFAULT 'hi', -- ISO 639-1 code
    target_level VARCHAR(10) DEFAULT 'B1', -- CEFR level
    current_level VARCHAR(10) DEFAULT 'A2',
    learning_goal TEXT,
    daily_goal_minutes INT DEFAULT 10,

    -- Location (for timezone)
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata',
    country_code VARCHAR(2),

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- User preferences (settings)
CREATE TABLE user_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,

    -- Notification preferences
    push_enabled BOOLEAN DEFAULT true,
    email_enabled BOOLEAN DEFAULT true,
    reminder_enabled BOOLEAN DEFAULT true,
    reminder_time TIME DEFAULT '09:00:00',

    -- App preferences
    theme VARCHAR(20) DEFAULT 'system', -- light, dark, system
    voice_speed FLOAT DEFAULT 1.0, -- 0.5 to 2.0
    voice_gender VARCHAR(10) DEFAULT 'female', -- male, female
    auto_play_audio BOOLEAN DEFAULT true,
    show_transcript BOOLEAN DEFAULT true,

    -- AI preferences
    conversation_style VARCHAR(20) DEFAULT 'friendly', -- formal, friendly, casual
    correction_frequency VARCHAR(20) DEFAULT 'balanced', -- immediate, balanced, end_only
    difficulty_adjustment BOOLEAN DEFAULT true,

    -- Privacy
    public_profile BOOLEAN DEFAULT false,
    show_on_leaderboard BOOLEAN DEFAULT true,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Refresh tokens
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    device_info JSONB,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    revoked_at TIMESTAMPTZ
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- Device tokens (for push notifications)
CREATE TABLE device_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) NOT NULL,
    platform VARCHAR(20) NOT NULL CHECK (platform IN ('ios', 'android', 'web')),
    device_info JSONB,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, token)
);

CREATE INDEX idx_device_tokens_user_id ON device_tokens(user_id);
```

#### Subscriptions & Payments

```sql
-- Subscription plans
CREATE TABLE subscription_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) NOT NULL, -- 'Free', 'Pro', 'Premium'
    slug VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,

    -- Pricing
    price_monthly DECIMAL(10, 2) NOT NULL,
    price_yearly DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',

    -- Features (JSONB for flexibility)
    features JSONB NOT NULL DEFAULT '{}',
    -- Example: {
    --   "conversations_per_day": 3,        -- -1 for unlimited
    --   "topics_access": "limited",        -- "limited", "all"
    --   "detailed_feedback": false,
    --   "offline_mode": false,
    --   "priority_support": false,
    --   "ad_free": false
    -- }

    -- Limits
    conversations_per_day INT DEFAULT 3, -- -1 for unlimited

    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- User subscriptions
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id UUID NOT NULL REFERENCES subscription_plans(id),

    status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'cancelled', 'expired', 'paused', 'trial')),

    -- Billing cycle
    billing_cycle VARCHAR(20) NOT NULL CHECK (billing_cycle IN ('monthly', 'yearly')),

    -- Dates
    starts_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ends_at TIMESTAMPTZ NOT NULL,
    trial_ends_at TIMESTAMPTZ,
    cancelled_at TIMESTAMPTZ,

    -- Payment provider info
    provider VARCHAR(20), -- 'razorpay', 'stripe'
    provider_subscription_id VARCHAR(255),
    provider_customer_id VARCHAR(255),

    -- Auto-renewal
    auto_renew BOOLEAN DEFAULT true,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_ends_at ON subscriptions(ends_at);

-- Payments/Transactions
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES subscriptions(id),

    -- Amount
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',

    -- Status
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'completed', 'failed', 'refunded')),

    -- Payment provider
    provider VARCHAR(20) NOT NULL, -- 'razorpay', 'stripe'
    provider_payment_id VARCHAR(255),
    provider_order_id VARCHAR(255),

    -- Invoice
    invoice_number VARCHAR(50) UNIQUE,
    invoice_url TEXT,

    -- Metadata
    metadata JSONB DEFAULT '{}',

    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_created_at ON payments(created_at);
```

#### Content (Topics, Scenarios, Lessons)

```sql
-- Topics (main categories)
CREATE TABLE topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    icon VARCHAR(50), -- Icon name or emoji
    color VARCHAR(7), -- Hex color

    -- Access control
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,

    -- Ordering
    display_order INT DEFAULT 0,

    -- Metadata
    metadata JSONB DEFAULT '{}',

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_topics_slug ON topics(slug);
CREATE INDEX idx_topics_is_active ON topics(is_active);

-- Scenarios (specific conversation situations)
CREATE TABLE scenarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,

    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL,
    description TEXT,

    -- Difficulty
    difficulty VARCHAR(20) DEFAULT 'intermediate'
        CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    cefr_level VARCHAR(10), -- A1, A2, B1, B2, C1, C2

    -- AI Configuration
    system_prompt TEXT NOT NULL, -- The main prompt for AI
    initial_message TEXT, -- AI's opening message
    context JSONB DEFAULT '{}', -- Additional context for AI

    -- Example prompts/questions
    sample_prompts JSONB DEFAULT '[]',
    -- Example: ["Tell me about yourself", "What are your strengths?"]

    -- Suggested vocabulary
    vocabulary JSONB DEFAULT '[]',
    -- Example: [{"word": "experience", "definition": "..."}]

    -- Access control
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,

    -- Stats
    times_played INT DEFAULT 0,
    avg_rating FLOAT,

    -- Ordering
    display_order INT DEFAULT 0,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(topic_id, slug)
);

CREATE INDEX idx_scenarios_topic_id ON scenarios(topic_id);
CREATE INDEX idx_scenarios_difficulty ON scenarios(difficulty);
CREATE INDEX idx_scenarios_is_active ON scenarios(is_active);

-- Lessons (structured learning content)
CREATE TABLE lessons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id UUID REFERENCES topics(id) ON DELETE SET NULL,

    title VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,

    -- Content
    content JSONB NOT NULL DEFAULT '{}',
    -- Example: {
    --   "sections": [
    --     {"type": "text", "content": "..."},
    --     {"type": "audio", "url": "..."},
    --     {"type": "exercise", "questions": [...]}
    --   ]
    -- }

    -- Difficulty
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    cefr_level VARCHAR(10),
    estimated_minutes INT DEFAULT 10,

    -- Prerequisites
    prerequisite_lesson_id UUID REFERENCES lessons(id),

    -- Access control
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,

    -- Ordering
    display_order INT DEFAULT 0,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_lessons_topic_id ON lessons(topic_id);
CREATE INDEX idx_lessons_slug ON lessons(slug);

-- Vocabulary lists
CREATE TABLE vocabulary_lists (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,

    -- Difficulty
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    cefr_level VARCHAR(10),

    -- Words (JSONB array)
    words JSONB NOT NULL DEFAULT '[]',
    -- Example: [
    --   {
    --     "word": "eloquent",
    --     "pronunciation": "/ˈeləkwənt/",
    --     "definition": "fluent or persuasive in speaking or writing",
    --     "example": "She gave an eloquent speech.",
    --     "audio_url": "..."
    --   }
    -- ]

    is_active BOOLEAN DEFAULT true,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Daily challenges
CREATE TABLE daily_challenges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    date DATE NOT NULL UNIQUE,

    challenge_type VARCHAR(50) NOT NULL,
    -- Types: 'conversation', 'vocabulary', 'pronunciation', 'quiz'

    title VARCHAR(200) NOT NULL,
    description TEXT,

    -- Challenge configuration
    config JSONB NOT NULL DEFAULT '{}',
    -- Example for conversation: {"scenario_id": "...", "min_messages": 10}
    -- Example for vocabulary: {"words": [...], "quiz_type": "matching"}

    -- Rewards
    xp_reward INT DEFAULT 50,
    coin_reward INT DEFAULT 10,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_daily_challenges_date ON daily_challenges(date);
```

#### Conversations & Feedback

```sql
-- Conversations (main conversation sessions)
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Linked content
    topic_id UUID REFERENCES topics(id) ON DELETE SET NULL,
    scenario_id UUID REFERENCES scenarios(id) ON DELETE SET NULL,

    -- Type
    conversation_type VARCHAR(30) DEFAULT 'free_talk'
        CHECK (conversation_type IN (
            'free_talk', 'scenario', 'impromptu',
            'read_aloud', 'daily_challenge'
        )),

    -- Session info
    session_id VARCHAR(50) NOT NULL UNIQUE, -- Short ID for WebSocket
    status VARCHAR(20) DEFAULT 'active'
        CHECK (status IN ('active', 'completed', 'abandoned')),

    -- Timing
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_seconds INT,

    -- Statistics
    message_count INT DEFAULT 0,
    user_message_count INT DEFAULT 0,
    word_count INT DEFAULT 0,

    -- Overall scores (calculated after completion)
    overall_score INT, -- 0-100
    pronunciation_score INT,
    grammar_score INT,
    vocabulary_score INT,
    fluency_score INT,

    -- Metadata
    metadata JSONB DEFAULT '{}',
    -- Example: {"device": "ios", "app_version": "1.0.0"}

    -- User notes
    user_notes TEXT,
    is_bookmarked BOOLEAN DEFAULT false,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_session_id ON conversations(session_id);
CREATE INDEX idx_conversations_status ON conversations(status);
CREATE INDEX idx_conversations_created_at ON conversations(created_at);
CREATE INDEX idx_conversations_user_id_created_at ON conversations(user_id, created_at DESC);

-- Conversation messages
CREATE TABLE conversation_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,

    -- Message content
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,

    -- Audio (for user messages)
    audio_url TEXT,
    audio_duration_ms INT,

    -- Transcription info (for user messages)
    transcription_confidence FLOAT, -- 0.0 to 1.0
    original_transcription TEXT, -- Before any corrections

    -- Message order
    sequence_number INT NOT NULL,

    -- Timing
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    processing_time_ms INT, -- How long AI took to respond

    -- Metadata
    metadata JSONB DEFAULT '{}',

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_conversation_messages_conversation_id ON conversation_messages(conversation_id);
CREATE INDEX idx_conversation_messages_sequence ON conversation_messages(conversation_id, sequence_number);

-- Feedback reports (detailed analysis of user speech)
CREATE TABLE feedback_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    message_id UUID REFERENCES conversation_messages(id) ON DELETE CASCADE,

    -- Feedback type
    feedback_type VARCHAR(30) NOT NULL
        CHECK (feedback_type IN ('message', 'session_summary')),

    -- Pronunciation feedback
    pronunciation JSONB DEFAULT '{}',
    -- Example: {
    --   "score": 85,
    --   "issues": [
    --     {"word": "thought", "expected": "θɔːt", "actual": "tɔːt", "type": "th_sound"}
    --   ],
    --   "suggestions": ["Practice the 'th' sound..."]
    -- }

    -- Grammar feedback
    grammar JSONB DEFAULT '{}',
    -- Example: {
    --   "score": 90,
    --   "errors": [
    --     {"original": "I goes to", "corrected": "I go to", "rule": "subject_verb_agreement"}
    --   ],
    --   "suggestions": [...]
    -- }

    -- Vocabulary feedback
    vocabulary JSONB DEFAULT '{}',
    -- Example: {
    --   "score": 78,
    --   "words_used": 150,
    --   "unique_words": 80,
    --   "advanced_words": ["eloquent", "meticulous"],
    --   "suggestions": ["Try using more varied vocabulary..."]
    -- }

    -- Fluency feedback
    fluency JSONB DEFAULT '{}',
    -- Example: {
    --   "score": 82,
    --   "words_per_minute": 120,
    --   "filler_words": {"um": 5, "uh": 3},
    --   "pause_count": 8,
    --   "suggestions": [...]
    -- }

    -- Overall summary (for session_summary type)
    summary JSONB DEFAULT '{}',
    -- Example: {
    --   "overall_score": 84,
    --   "ielts_band_estimate": 6.5,
    --   "strengths": ["Good vocabulary", "Clear pronunciation"],
    --   "areas_to_improve": ["Grammar accuracy", "Reduce filler words"],
    --   "recommended_topics": ["...", "..."],
    --   "key_corrections": [...]
    -- }

    -- AI-generated text feedback
    text_feedback TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_feedback_reports_conversation_id ON feedback_reports(conversation_id);
CREATE INDEX idx_feedback_reports_message_id ON feedback_reports(message_id);
```

#### Progress & Analytics

```sql
-- User progress (skill-based tracking)
CREATE TABLE user_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Skill being tracked
    skill VARCHAR(30) NOT NULL
        CHECK (skill IN (
            'overall', 'pronunciation', 'grammar',
            'vocabulary', 'fluency', 'listening'
        )),

    -- Current level
    score INT DEFAULT 0, -- 0-100
    level VARCHAR(10) DEFAULT 'A1', -- CEFR level

    -- Historical best
    best_score INT DEFAULT 0,

    -- Streak (calculated)
    current_streak INT DEFAULT 0,
    longest_streak INT DEFAULT 0,

    -- Activity counts
    total_sessions INT DEFAULT 0,
    total_practice_minutes INT DEFAULT 0,

    -- Last activity
    last_practiced_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, skill)
);

CREATE INDEX idx_user_progress_user_id ON user_progress(user_id);

-- Daily stats (for tracking daily activity)
CREATE TABLE daily_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,

    -- Activity
    conversations_count INT DEFAULT 0,
    messages_count INT DEFAULT 0,
    practice_minutes INT DEFAULT 0,
    words_spoken INT DEFAULT 0,

    -- Scores (average of the day)
    avg_pronunciation_score INT,
    avg_grammar_score INT,
    avg_vocabulary_score INT,
    avg_fluency_score INT,

    -- Achievements
    xp_earned INT DEFAULT 0,
    coins_earned INT DEFAULT 0,

    -- Goals
    daily_goal_met BOOLEAN DEFAULT false,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, date)
);

CREATE INDEX idx_daily_stats_user_id_date ON daily_stats(user_id, date DESC);

-- Skill history (for progress charts)
CREATE TABLE skill_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    skill VARCHAR(30) NOT NULL,
    score INT NOT NULL,

    -- Source of this score
    conversation_id UUID REFERENCES conversations(id) ON DELETE SET NULL,

    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_skill_history_user_id ON skill_history(user_id);
CREATE INDEX idx_skill_history_recorded_at ON skill_history(user_id, recorded_at DESC);
```

#### Gamification

```sql
-- Achievements (definitions)
CREATE TABLE achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,

    -- Visual
    icon VARCHAR(50),
    badge_image_url TEXT,

    -- Achievement type
    category VARCHAR(30) NOT NULL
        CHECK (category IN (
            'milestone', 'streak', 'skill',
            'social', 'challenge', 'special'
        )),

    -- Requirements (JSONB for flexibility)
    requirements JSONB NOT NULL DEFAULT '{}',
    -- Examples:
    -- {"type": "conversations_count", "value": 10}
    -- {"type": "streak_days", "value": 7}
    -- {"type": "skill_score", "skill": "pronunciation", "value": 90}

    -- Rewards
    xp_reward INT DEFAULT 0,
    coin_reward INT DEFAULT 0,

    -- Rarity
    rarity VARCHAR(20) DEFAULT 'common'
        CHECK (rarity IN ('common', 'rare', 'epic', 'legendary')),

    is_active BOOLEAN DEFAULT true,
    is_secret BOOLEAN DEFAULT false, -- Hidden until earned

    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- User achievements (earned)
CREATE TABLE user_achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_id UUID NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,

    -- Progress (for incremental achievements)
    progress INT DEFAULT 0,
    target INT NOT NULL,

    -- Status
    is_completed BOOLEAN DEFAULT false,
    completed_at TIMESTAMPTZ,

    -- Claimed rewards
    rewards_claimed BOOLEAN DEFAULT false,
    claimed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, achievement_id)
);

CREATE INDEX idx_user_achievements_user_id ON user_achievements(user_id);

-- XP transactions
CREATE TABLE xp_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    amount INT NOT NULL, -- Can be negative for penalties

    -- Source
    source_type VARCHAR(30) NOT NULL
        CHECK (source_type IN (
            'conversation', 'achievement', 'daily_bonus',
            'streak_bonus', 'challenge', 'referral', 'admin'
        )),
    source_id UUID, -- ID of conversation, achievement, etc.

    description TEXT,

    -- Running total
    balance_after INT NOT NULL,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_xp_transactions_user_id ON xp_transactions(user_id);
CREATE INDEX idx_xp_transactions_created_at ON xp_transactions(user_id, created_at DESC);

-- Coin transactions
CREATE TABLE coin_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    amount INT NOT NULL, -- Negative for spending

    -- Source/Purpose
    transaction_type VARCHAR(30) NOT NULL
        CHECK (transaction_type IN (
            'earned', 'spent', 'purchased', 'bonus', 'refund', 'admin'
        )),
    source_type VARCHAR(30),
    source_id UUID,

    description TEXT,

    -- Running total
    balance_after INT NOT NULL,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_coin_transactions_user_id ON coin_transactions(user_id);

-- User streaks
CREATE TABLE user_streaks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,

    current_streak INT DEFAULT 0,
    longest_streak INT DEFAULT 0,

    last_activity_date DATE,
    streak_start_date DATE,

    -- Freeze (skip day without breaking streak)
    freeze_count INT DEFAULT 0, -- Available freezes
    freeze_used_date DATE, -- Last date freeze was used

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Leaderboard (materialized/cached)
CREATE TABLE leaderboard_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Leaderboard type
    leaderboard_type VARCHAR(30) NOT NULL
        CHECK (leaderboard_type IN ('weekly', 'monthly', 'all_time')),

    -- Period (for weekly/monthly)
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,

    -- Score (XP earned in period)
    score INT DEFAULT 0,

    -- Rank (calculated)
    rank INT,

    -- User info snapshot (for display without joins)
    display_name VARCHAR(50),
    avatar_url TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, leaderboard_type, period_start)
);

CREATE INDEX idx_leaderboard_entries_type_period ON leaderboard_entries(leaderboard_type, period_start);
CREATE INDEX idx_leaderboard_entries_rank ON leaderboard_entries(leaderboard_type, period_start, rank);
```

#### Notifications

```sql
-- Notifications
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    -- Content
    title VARCHAR(200) NOT NULL,
    body TEXT NOT NULL,

    -- Type and action
    notification_type VARCHAR(30) NOT NULL
        CHECK (notification_type IN (
            'achievement', 'streak', 'reminder', 'promotion',
            'system', 'social', 'challenge'
        )),

    -- Deep link
    action_url TEXT,
    action_data JSONB DEFAULT '{}',

    -- Status
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMPTZ,

    -- Delivery status
    push_sent BOOLEAN DEFAULT false,
    push_sent_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = false;
CREATE INDEX idx_notifications_created_at ON notifications(user_id, created_at DESC);
```

#### Audit & System

```sql
-- Audit logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Actor
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,

    -- Action
    action VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID,

    -- Changes
    old_values JSONB,
    new_values JSONB,

    -- Context
    ip_address INET,
    user_agent TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- System configuration
CREATE TABLE system_config (
    key VARCHAR(100) PRIMARY KEY,
    value JSONB NOT NULL,
    description TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 5.3 Database Indexes Summary

```sql
-- Performance-critical indexes already included in table definitions above

-- Additional composite indexes for common queries
CREATE INDEX idx_conversations_user_status_date
    ON conversations(user_id, status, created_at DESC);

CREATE INDEX idx_feedback_conversation_type
    ON feedback_reports(conversation_id, feedback_type);

CREATE INDEX idx_messages_conversation_role
    ON conversation_messages(conversation_id, role);

-- Full-text search indexes
CREATE INDEX idx_topics_search ON topics USING GIN (to_tsvector('english', name || ' ' || COALESCE(description, '')));
CREATE INDEX idx_scenarios_search ON scenarios USING GIN (to_tsvector('english', name || ' ' || COALESCE(description, '')));
CREATE INDEX idx_lessons_search ON lessons USING GIN (to_tsvector('english', title || ' ' || COALESCE(description, '')));
```

---

## 6. Request-Response Flow

### 6.1 Standard API Request Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          STANDARD API REQUEST FLOW                               │
└─────────────────────────────────────────────────────────────────────────────────┘

 Client Request
       │
       ▼
┌──────────────────┐
│  API Gateway     │  ← Rate limiting, SSL termination
│  (Kong)          │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  FastAPI App     │
│  (main.py)       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Middleware      │  ← Logging, CORS, Metrics
│  Stack           │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Router          │  ← Route matching
│  (api/router.py) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Dependencies    │  ← Auth verification, DB session
│  (api/deps.py)   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Route Handler   │  ← Request validation (Pydantic)
│  (*/router.py)   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Service Layer   │  ← Business logic
│  (*/service.py)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Repository      │  ← Data access
│  Layer           │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Database        │  ← PostgreSQL
│  (SQLAlchemy)    │
└────────┬─────────┘
         │
         ▼
   Response (JSON)
```

### 6.2 Detailed File-to-File Flow Example: User Login

```
Request: POST /api/v1/auth/login
Body: {"email": "user@example.com", "password": "secret123"}

┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 1: main.py - Application Entry                                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  app = FastAPI()                                                                 │
│  app.include_router(api_router, prefix="/api")                                   │
│                                                                                  │
│  → Routes to: app/api/router.py                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 2: api/router.py - API Version Router                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  api_router = APIRouter()                                                        │
│  api_router.include_router(v1_router, prefix="/v1")                              │
│                                                                                  │
│  → Routes to: app/api/v1/router.py                                               │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 3: api/v1/router.py - V1 Module Router                                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  v1_router = APIRouter()                                                         │
│  v1_router.include_router(auth_router, prefix="/auth", tags=["auth"])            │
│                                                                                  │
│  → Routes to: app/api/v1/auth/router.py                                          │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 4: api/v1/auth/router.py - Auth Route Handler                               │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  @router.post("/login", response_model=TokenResponse)                            │
│  async def login(                                                                │
│      credentials: LoginRequest,           # ← Validates via schemas.py           │
│      db: AsyncSession = Depends(get_db),  # ← From dependencies.py               │
│      auth_service: AuthService = Depends(get_auth_service)                       │
│  ):                                                                              │
│      return await auth_service.authenticate(credentials, db)                     │
│                                                                                  │
│  → Calls: app/api/v1/auth/service.py                                             │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 5: api/v1/auth/schemas.py - Request Validation                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  class LoginRequest(BaseModel):                                                  │
│      email: EmailStr                                                             │
│      password: str = Field(..., min_length=8)                                    │
│                                                                                  │
│  class TokenResponse(BaseModel):                                                 │
│      access_token: str                                                           │
│      refresh_token: str                                                          │
│      token_type: str = "bearer"                                                  │
│      expires_in: int                                                             │
│      user: UserResponse                                                          │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 6: api/v1/auth/service.py - Business Logic                                  │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  class AuthService:                                                              │
│      def __init__(self, user_repo: UserRepository):                              │
│          self.user_repo = user_repo                                              │
│                                                                                  │
│      async def authenticate(self, credentials: LoginRequest, db) -> TokenResp:   │
│          # 1. Find user by email                                                 │
│          user = await self.user_repo.get_by_email(db, credentials.email)         │
│                                                                                  │
│          # 2. Verify password                                                    │
│          if not verify_password(credentials.password, user.password_hash):       │
│              raise InvalidCredentialsException()                                 │
│                                                                                  │
│          # 3. Generate tokens                                                    │
│          access_token = create_access_token(user.id)   # ← core/security.py      │
│          refresh_token = create_refresh_token(user.id)                           │
│                                                                                  │
│          # 4. Store refresh token                                                │
│          await self.user_repo.store_refresh_token(db, user.id, refresh_token)    │
│                                                                                  │
│          return TokenResponse(...)                                               │
│                                                                                  │
│  → Calls: app/db/repositories/user_repository.py                                 │
│  → Calls: app/core/security.py                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 7: db/repositories/user_repository.py - Data Access                         │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  class UserRepository:                                                           │
│      async def get_by_email(self, db: AsyncSession, email: str) -> User:         │
│          query = select(User).where(User.email == email)                         │
│          result = await db.execute(query)                                        │
│          user = result.scalar_one_or_none()                                      │
│          if not user:                                                            │
│              raise UserNotFoundException()                                       │
│          return user                                                             │
│                                                                                  │
│  → Uses: app/db/models/user.py                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Step 8: core/security.py - Token Generation                                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  def create_access_token(user_id: UUID) -> str:                                  │
│      payload = {                                                                 │
│          "sub": str(user_id),                                                    │
│          "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE),      │
│          "type": "access"                                                        │
│      }                                                                           │
│      return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)                 │
│                                                                                  │
│  → Uses: app/core/config.py for SECRET_KEY                                       │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ Response: 200 OK                                                                 │
├─────────────────────────────────────────────────────────────────────────────────┤
│  {                                                                               │
│    "access_token": "eyJhbGciOiJIUzI1NiIs...",                                    │
│    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",                                   │
│    "token_type": "bearer",                                                       │
│    "expires_in": 3600,                                                           │
│    "user": {                                                                     │
│      "id": "550e8400-e29b-41d4-a716-446655440000",                               │
│      "email": "user@example.com",                                                │
│      "full_name": "John Doe"                                                     │
│    }                                                                             │
│  }                                                                               │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. WebSocket Architecture

### 7.1 WebSocket Connection Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         WEBSOCKET CONNECTION FLOW                                │
└─────────────────────────────────────────────────────────────────────────────────┘

Client                                                              Server
   │                                                                   │
   │  1. POST /api/v1/conversations (Create session)                   │
   │─────────────────────────────────────────────────────────────────>│
   │                                                                   │
   │  Response: {session_id: "abc123", ws_url: "/ws/v1/..."}          │
   │<─────────────────────────────────────────────────────────────────│
   │                                                                   │
   │  2. WebSocket Connect /ws/v1/conversation/abc123?token=JWT       │
   │═══════════════════════════════════════════════════════════════>│
   │                                                                   │
   │  3. Connected: {type: "connected", session_id: "abc123"}         │
   │<═══════════════════════════════════════════════════════════════│
   │                                                                   │
   │  4. Send Audio: {type: "audio", data: base64_audio_chunk}        │
   │═══════════════════════════════════════════════════════════════>│
   │                                                                   │
   │  5. Transcription: {type: "transcript", text: "Hello", final: f} │
   │<═══════════════════════════════════════════════════════════════│
   │                                                                   │
   │  6. AI Response: {type: "response", text: "Hi!", audio: base64}  │
   │<═══════════════════════════════════════════════════════════════│
   │                                                                   │
   │  7. Feedback: {type: "feedback", pronunciation: {...}}           │
   │<═══════════════════════════════════════════════════════════════│
   │                                                                   │
   │  ... conversation continues ...                                   │
   │                                                                   │
   │  8. End: {type: "end"}                                           │
   │═══════════════════════════════════════════════════════════════>│
   │                                                                   │
   │  9. Summary: {type: "summary", report: {...}}                    │
   │<═══════════════════════════════════════════════════════════════│
   │                                                                   │
   │  10. Connection Closed                                            │
   │<═══════════════════════════════════════════════════════════════│
```

### 7.2 WebSocket Message Types

```python
# app/websocket/events.py

from enum import Enum
from pydantic import BaseModel
from typing import Optional, Any

class WSMessageType(str, Enum):
    # Client → Server
    AUDIO = "audio"                    # Audio chunk from client
    TEXT = "text"                      # Text message (for text chat)
    END = "end"                        # End conversation
    PING = "ping"                      # Keep-alive ping

    # Server → Client
    CONNECTED = "connected"            # Connection established
    TRANSCRIPT = "transcript"          # Speech transcription (partial/final)
    RESPONSE = "response"              # AI response (text + audio)
    FEEDBACK = "feedback"              # Real-time feedback
    SUMMARY = "summary"                # Session summary
    ERROR = "error"                    # Error message
    PONG = "pong"                      # Keep-alive pong

class WSMessage(BaseModel):
    type: WSMessageType
    data: Optional[Any] = None
    timestamp: Optional[str] = None

# Specific message schemas
class AudioMessage(BaseModel):
    type: str = "audio"
    data: str  # Base64 encoded audio
    sequence: int

class TranscriptMessage(BaseModel):
    type: str = "transcript"
    text: str
    is_final: bool
    confidence: float

class ResponseMessage(BaseModel):
    type: str = "response"
    text: str
    audio: Optional[str] = None  # Base64 encoded audio
    sequence: int

class FeedbackMessage(BaseModel):
    type: str = "feedback"
    pronunciation: Optional[dict] = None
    grammar: Optional[dict] = None
    suggestions: Optional[list] = None
```

---

## 8. AI Service Integration

### 8.1 Provider-Agnostic Interface Design

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                       AI SERVICE PROVIDER ARCHITECTURE                           │
└─────────────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────────────┐
                              │    AI Factory       │
                              │  (ai/factory.py)    │
                              └──────────┬──────────┘
                                         │
                                         │ Creates instances based on config
                                         │
            ┌────────────────────────────┼────────────────────────────┐
            │                            │                            │
            ▼                            ▼                            ▼
    ┌───────────────┐           ┌───────────────┐           ┌───────────────┐
    │ STT Interface │           │ LLM Interface │           │ TTS Interface │
    │ (Abstract)    │           │ (Abstract)    │           │ (Abstract)    │
    └───────┬───────┘           └───────┬───────┘           └───────┬───────┘
            │                           │                           │
    ┌───────┼───────┐           ┌───────┼───────┐           ┌───────┼───────┐
    │       │       │           │       │       │           │       │       │
    ▼       ▼       ▼           ▼       ▼       ▼           ▼       ▼       ▼
┌──────┐┌──────┐┌──────┐   ┌──────┐┌──────┐┌──────┐   ┌──────┐┌──────┐┌──────┐
│Deep- ││Whisp-││Azure │   │OpenAI││Claude││Azure │   │Eleven││Azure ││Google│
│gram  ││er    ││Speech│   │GPT-4o││3.5   ││OpenAI│   │Labs  ││TTS   ││TTS   │
└──────┘└──────┘└──────┘   └──────┘└──────┘└──────┘   └──────┘└──────┘└──────┘
```

### 8.2 Interface Definitions

```python
# app/ai/interfaces/stt_interface.py

from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
from dataclasses import dataclass

@dataclass
class TranscriptionResult:
    text: str
    is_final: bool
    confidence: float
    words: Optional[list] = None  # Word-level timestamps

class STTProvider(ABC):
    """Abstract interface for Speech-to-Text providers"""

    @abstractmethod
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en",
        sample_rate: int = 16000
    ) -> AsyncIterator[TranscriptionResult]:
        """Stream audio and yield transcription results"""
        pass

    @abstractmethod
    async def transcribe_file(
        self,
        audio_data: bytes,
        language: str = "en"
    ) -> TranscriptionResult:
        """Transcribe a complete audio file"""
        pass


# app/ai/interfaces/llm_interface.py

from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
from dataclasses import dataclass

@dataclass
class Message:
    role: str  # 'system', 'user', 'assistant'
    content: str

@dataclass
class LLMResponse:
    content: str
    finish_reason: Optional[str] = None
    usage: Optional[dict] = None

class LLMProvider(ABC):
    """Abstract interface for LLM providers"""

    @abstractmethod
    async def generate(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> LLMResponse:
        """Generate a complete response"""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        messages: list[Message],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> AsyncIterator[str]:
        """Stream response tokens"""
        pass


# app/ai/interfaces/tts_interface.py

from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
from dataclasses import dataclass

@dataclass
class VoiceConfig:
    voice_id: str
    speed: float = 1.0
    pitch: float = 1.0

class TTSProvider(ABC):
    """Abstract interface for Text-to-Speech providers"""

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice: VoiceConfig
    ) -> bytes:
        """Synthesize complete audio"""
        pass

    @abstractmethod
    async def synthesize_stream(
        self,
        text: str,
        voice: VoiceConfig
    ) -> AsyncIterator[bytes]:
        """Stream audio chunks as they're generated"""
        pass

    @abstractmethod
    def get_available_voices(self) -> list[dict]:
        """List available voices"""
        pass
```

### 8.3 Provider Implementation Example

```python
# app/ai/providers/stt/deepgram_stt.py

from deepgram import DeepgramClient, LiveTranscriptionEvents
from app.ai.interfaces.stt_interface import STTProvider, TranscriptionResult
from app.core.config import settings
import asyncio
from typing import AsyncIterator

class DeepgramSTT(STTProvider):
    def __init__(self):
        self.client = DeepgramClient(settings.DEEPGRAM_API_KEY)

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en",
        sample_rate: int = 16000
    ) -> AsyncIterator[TranscriptionResult]:
        """Stream audio to Deepgram and yield transcriptions"""

        # Create live transcription connection
        connection = self.client.listen.live.v("1")

        results_queue = asyncio.Queue()

        # Set up event handlers
        def on_message(self, result, **kwargs):
            transcript = result.channel.alternatives[0]
            results_queue.put_nowait(TranscriptionResult(
                text=transcript.transcript,
                is_final=result.is_final,
                confidence=transcript.confidence,
                words=[{
                    "word": w.word,
                    "start": w.start,
                    "end": w.end
                } for w in transcript.words] if transcript.words else None
            ))

        connection.on(LiveTranscriptionEvents.Transcript, on_message)

        # Start connection
        options = {
            "model": "nova-2",
            "language": language,
            "encoding": "opus",
            "sample_rate": sample_rate,
            "channels": 1,
            "interim_results": True,
            "punctuate": True,
        }

        await connection.start(options)

        # Stream audio and yield results
        async def send_audio():
            async for chunk in audio_stream:
                await connection.send(chunk)
            await connection.finish()

        send_task = asyncio.create_task(send_audio())

        try:
            while True:
                try:
                    result = await asyncio.wait_for(
                        results_queue.get(),
                        timeout=30.0
                    )
                    yield result
                except asyncio.TimeoutError:
                    break
        finally:
            send_task.cancel()

    async def transcribe_file(
        self,
        audio_data: bytes,
        language: str = "en"
    ) -> TranscriptionResult:
        """Transcribe complete audio file"""
        response = await self.client.listen.prerecorded.v("1").transcribe_file(
            {"buffer": audio_data},
            {"model": "nova-2", "language": language}
        )

        transcript = response.results.channels[0].alternatives[0]
        return TranscriptionResult(
            text=transcript.transcript,
            is_final=True,
            confidence=transcript.confidence
        )
```

### 8.4 AI Factory (Provider Selection)

```python
# app/ai/factory.py

from app.core.config import settings
from app.ai.interfaces.stt_interface import STTProvider
from app.ai.interfaces.llm_interface import LLMProvider
from app.ai.interfaces.tts_interface import TTSProvider

# Import providers
from app.ai.providers.stt.deepgram_stt import DeepgramSTT
from app.ai.providers.stt.whisper_stt import WhisperSTT
from app.ai.providers.llm.openai_llm import OpenAILLM
from app.ai.providers.llm.anthropic_llm import AnthropicLLM
from app.ai.providers.tts.elevenlabs_tts import ElevenLabsTTS
from app.ai.providers.tts.azure_tts import AzureTTS

class AIServiceFactory:
    """Factory for creating AI service provider instances"""

    _stt_providers = {
        "deepgram": DeepgramSTT,
        "whisper": WhisperSTT,
    }

    _llm_providers = {
        "openai": OpenAILLM,
        "anthropic": AnthropicLLM,
    }

    _tts_providers = {
        "elevenlabs": ElevenLabsTTS,
        "azure": AzureTTS,
    }

    @classmethod
    def get_stt_provider(cls, provider: str = None) -> STTProvider:
        """Get STT provider instance"""
        provider = provider or settings.STT_PROVIDER
        if provider not in cls._stt_providers:
            raise ValueError(f"Unknown STT provider: {provider}")
        return cls._stt_providers[provider]()

    @classmethod
    def get_llm_provider(cls, provider: str = None) -> LLMProvider:
        """Get LLM provider instance"""
        provider = provider or settings.LLM_PROVIDER
        if provider not in cls._llm_providers:
            raise ValueError(f"Unknown LLM provider: {provider}")
        return cls._llm_providers[provider]()

    @classmethod
    def get_tts_provider(cls, provider: str = None) -> TTSProvider:
        """Get TTS provider instance"""
        provider = provider or settings.TTS_PROVIDER
        if provider not in cls._tts_providers:
            raise ValueError(f"Unknown TTS provider: {provider}")
        return cls._tts_providers[provider]()


# Usage in dependency injection
def get_stt_provider() -> STTProvider:
    return AIServiceFactory.get_stt_provider()

def get_llm_provider() -> LLMProvider:
    return AIServiceFactory.get_llm_provider()

def get_tts_provider() -> TTSProvider:
    return AIServiceFactory.get_tts_provider()
```

---

## 9. Background Tasks

### 9.1 ARQ Worker Configuration

```python
# app/tasks/worker.py

from arq import create_pool
from arq.connections import RedisSettings
from app.core.config import settings

async def startup(ctx):
    """Initialize resources on worker startup"""
    # Create database connection pool
    # Initialize AI services
    pass

async def shutdown(ctx):
    """Cleanup on worker shutdown"""
    pass

class WorkerSettings:
    """ARQ worker configuration"""

    redis_settings = RedisSettings(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        password=settings.REDIS_PASSWORD,
    )

    functions = [
        # Import task functions
        "app.tasks.feedback_tasks.generate_feedback",
        "app.tasks.feedback_tasks.generate_session_summary",
        "app.tasks.analytics_tasks.process_conversation_analytics",
        "app.tasks.notification_tasks.send_push_notification",
        "app.tasks.notification_tasks.send_email",
        "app.tasks.cleanup_tasks.cleanup_expired_sessions",
    ]

    on_startup = startup
    on_shutdown = shutdown

    # Concurrency settings
    max_jobs = 10
    job_timeout = 300  # 5 minutes

    # Retry settings
    max_tries = 3
    retry_delay = 60  # 1 minute
```

### 9.2 Task Definitions

```python
# app/tasks/feedback_tasks.py

from arq import ArqRedis
from app.ai.factory import AIServiceFactory
from app.db.session import get_async_session
from app.db.repositories.feedback_repository import FeedbackRepository

async def generate_feedback(
    ctx: dict,
    conversation_id: str,
    message_id: str,
    audio_url: str,
    transcript: str
):
    """Generate feedback for a user message (runs async)"""

    async with get_async_session() as db:
        # Get AI providers
        pronunciation_assessor = AIServiceFactory.get_pronunciation_assessor()
        grammar_checker = AIServiceFactory.get_grammar_checker()

        # Run assessments in parallel
        pronunciation_result, grammar_result = await asyncio.gather(
            pronunciation_assessor.assess(audio_url, transcript),
            grammar_checker.check(transcript)
        )

        # Store feedback
        feedback_repo = FeedbackRepository()
        await feedback_repo.create_message_feedback(
            db,
            conversation_id=conversation_id,
            message_id=message_id,
            pronunciation=pronunciation_result,
            grammar=grammar_result
        )

        # Notify client via WebSocket
        await notify_feedback_ready(conversation_id, message_id)


async def generate_session_summary(
    ctx: dict,
    conversation_id: str
):
    """Generate end-of-session summary report"""

    async with get_async_session() as db:
        # Get all messages and feedback
        conversation_repo = ConversationRepository()
        conversation = await conversation_repo.get_with_messages(db, conversation_id)

        # Generate comprehensive summary using LLM
        llm = AIServiceFactory.get_llm_provider()
        summary = await llm.generate_summary(conversation)

        # Calculate aggregate scores
        scores = calculate_aggregate_scores(conversation)

        # Store summary
        feedback_repo = FeedbackRepository()
        await feedback_repo.create_session_summary(
            db,
            conversation_id=conversation_id,
            summary=summary,
            scores=scores
        )

        # Update user progress
        await update_user_progress(db, conversation.user_id, scores)
```

---

## 10. Security Implementation

### 10.1 Authentication Flow

```python
# app/core/security.py

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(
    user_id: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode = {
        "sub": user_id,
        "exp": expire,
        "type": "access",
        "jti": secrets.token_urlsafe(16)  # Unique token ID
    }

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

def create_refresh_token(user_id: str) -> str:
    expire = datetime.utcnow() + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    to_encode = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh",
        "jti": secrets.token_urlsafe(32)
    }

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        raise InvalidTokenException()
```

### 10.2 API Dependencies for Auth

```python
# app/api/deps.py

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import decode_token
from app.db.session import get_db
from app.db.repositories.user_repository import UserRepository
from sqlalchemy.ext.asyncio import AsyncSession

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
):
    """Dependency to get current authenticated user"""
    token = credentials.credentials

    try:
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

    user_repo = UserRepository()
    user = await user_repo.get_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )

    if user.is_banned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is banned"
        )

    return user

async def get_current_admin_user(
    current_user = Depends(get_current_user)
):
    """Dependency to ensure user is admin"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
    db: AsyncSession = Depends(get_db)
):
    """Dependency for optional authentication"""
    if credentials is None:
        return None

    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None
```

---

## 11. Error Handling

### 11.1 Custom Exception Classes

```python
# app/core/exceptions.py

from fastapi import HTTPException, status

class AppException(Exception):
    """Base exception for application"""
    def __init__(self, message: str, code: str = None):
        self.message = message
        self.code = code or "UNKNOWN_ERROR"
        super().__init__(self.message)

class NotFoundException(AppException):
    """Resource not found"""
    pass

class UnauthorizedException(AppException):
    """Authentication failed"""
    pass

class ForbiddenException(AppException):
    """Access denied"""
    pass

class ValidationException(AppException):
    """Validation error"""
    pass

class ConflictException(AppException):
    """Resource conflict"""
    pass

class RateLimitException(AppException):
    """Rate limit exceeded"""
    pass

class ExternalServiceException(AppException):
    """External service error"""
    pass

# Specific exceptions
class UserNotFoundException(NotFoundException):
    def __init__(self):
        super().__init__("User not found", "USER_NOT_FOUND")

class InvalidCredentialsException(UnauthorizedException):
    def __init__(self):
        super().__init__("Invalid credentials", "INVALID_CREDENTIALS")

class ConversationNotFoundException(NotFoundException):
    def __init__(self):
        super().__init__("Conversation not found", "CONVERSATION_NOT_FOUND")

class SubscriptionRequiredException(ForbiddenException):
    def __init__(self):
        super().__init__("Premium subscription required", "SUBSCRIPTION_REQUIRED")

class DailyLimitExceededException(RateLimitException):
    def __init__(self):
        super().__init__("Daily conversation limit exceeded", "DAILY_LIMIT_EXCEEDED")
```

### 11.2 Exception Handlers

```python
# app/core/exception_handlers.py

from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.exceptions import (
    AppException, NotFoundException, UnauthorizedException,
    ForbiddenException, ValidationException, RateLimitException
)
import structlog

logger = structlog.get_logger()

async def app_exception_handler(request: Request, exc: AppException):
    """Handle custom application exceptions"""

    status_code = 500
    if isinstance(exc, NotFoundException):
        status_code = 404
    elif isinstance(exc, UnauthorizedException):
        status_code = 401
    elif isinstance(exc, ForbiddenException):
        status_code = 403
    elif isinstance(exc, ValidationException):
        status_code = 422
    elif isinstance(exc, RateLimitException):
        status_code = 429

    logger.warning(
        "Application exception",
        exception_type=type(exc).__name__,
        code=exc.code,
        message=exc.message,
        path=request.url.path
    )

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message
            }
        }
    )

async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""

    logger.error(
        "Unexpected exception",
        exception_type=type(exc).__name__,
        message=str(exc),
        path=request.url.path,
        exc_info=True
    )

    # Don't expose internal errors to client
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred"
            }
        }
    )
```

---

## 12. Logging & Monitoring

### 12.1 Structured Logging Setup

```python
# app/core/logging.py

import structlog
from app.core.config import settings

def setup_logging():
    """Configure structured logging"""

    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.ENVIRONMENT == "production":
        # JSON output for production
        processors.append(structlog.processors.JSONRenderer())
    else:
        # Pretty console output for development
        processors.append(structlog.dev.ConsoleRenderer())

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(settings.LOG_LEVEL),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
```

### 12.2 Request Logging Middleware

```python
# app/middleware/logging.py

import time
import structlog
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from nanoid import generate

logger = structlog.get_logger()

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Generate request ID
        request_id = generate(size=12)

        # Bind request context
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )

        # Add request ID to response headers
        start_time = time.perf_counter()

        response = await call_next(request)

        # Log request completion
        process_time = (time.perf_counter() - start_time) * 1000

        logger.info(
            "Request completed",
            status_code=response.status_code,
            duration_ms=round(process_time, 2)
        )

        response.headers["X-Request-ID"] = request_id

        return response
```

### 12.3 Prometheus Metrics

```python
# app/middleware/metrics.py

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

# Define metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
)

CONVERSATION_COUNT = Counter(
    "conversations_total",
    "Total conversations started",
    ["type"]
)

AI_LATENCY = Histogram(
    "ai_service_latency_seconds",
    "AI service latency",
    ["service", "provider"],
    buckets=[0.1, 0.25, 0.5, 1.0, 2.0, 5.0]
)

class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip metrics endpoint
        if request.url.path == "/metrics":
            return await call_next(request)

        # Track request
        with REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=request.url.path
        ).time():
            response = await call_next(request)

        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()

        return response

# Metrics endpoint
async def metrics_endpoint():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
```

---

## 13. Testing Strategy

### 13.1 Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── unit/                    # Unit tests (no external dependencies)
│   ├── test_services/
│   │   ├── test_user_service.py
│   │   └── test_gamification_service.py
│   ├── test_utils/
│   │   └── test_validators.py
│   └── test_ai/
│       └── test_prompts.py
├── integration/             # Integration tests (with DB, Redis)
│   ├── test_api/
│   │   ├── test_auth.py
│   │   ├── test_conversations.py
│   │   └── test_users.py
│   └── test_repositories/
│       └── test_user_repository.py
└── e2e/                     # End-to-end tests
    └── test_conversation_flow.py
```

### 13.2 Test Fixtures

```python
# tests/conftest.py

import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.core.config import settings

# Test database URL
TEST_DATABASE_URL = settings.DATABASE_URL.replace(
    settings.POSTGRES_DB,
    f"{settings.POSTGRES_DB}_test"
)

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()

@pytest.fixture
async def db_session(test_engine):
    async_session = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session
        await session.rollback()

@pytest.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()

@pytest.fixture
async def authenticated_client(client, test_user):
    """Client with authentication token"""
    response = await client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "testpassword123"
    })
    token = response.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client

@pytest.fixture
async def test_user(db_session):
    """Create test user"""
    from app.db.models.user import User
    from app.core.security import get_password_hash

    user = User(
        email="test@example.com",
        password_hash=get_password_hash("testpassword123"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user
```

---

## 14. Production Best Practices

### 14.1 Configuration Management

```python
# app/core/config.py

from pydantic_settings import BaseSettings
from pydantic import Field, PostgresDsn, RedisDsn
from typing import Optional
from functools import lru_cache

class Settings(BaseSettings):
    """Application settings from environment variables"""

    # Environment
    ENVIRONMENT: str = Field(default="development")
    DEBUG: bool = Field(default=False)

    # API
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "English AI Communication App"

    # Security
    SECRET_KEY: str = Field(..., min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # Database
    POSTGRES_HOST: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str

    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Connection pool
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_HOST: str
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    @property
    def REDIS_URL(self) -> str:
        password = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{password}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # AI Providers
    STT_PROVIDER: str = "deepgram"  # deepgram, whisper, azure
    LLM_PROVIDER: str = "openai"    # openai, anthropic, azure
    TTS_PROVIDER: str = "elevenlabs" # elevenlabs, azure, google

    # API Keys
    DEEPGRAM_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    ELEVENLABS_API_KEY: Optional[str] = None
    AZURE_SPEECH_KEY: Optional[str] = None
    AZURE_SPEECH_REGION: Optional[str] = None

    # AWS
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "ap-south-1"
    S3_BUCKET_NAME: Optional[str] = None

    # Payments
    RAZORPAY_KEY_ID: Optional[str] = None
    RAZORPAY_KEY_SECRET: Optional[str] = None
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None

    # Firebase
    FIREBASE_CREDENTIALS_PATH: Optional[str] = None

    # Sentry
    SENTRY_DSN: Optional[str] = None

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
```

### 14.2 Application Entry Point

```python
# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sentry_sdk

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.events import startup_handler, shutdown_handler
from app.core.exception_handlers import app_exception_handler, generic_exception_handler
from app.core.exceptions import AppException
from app.api.router import api_router
from app.websocket.conversation_ws import conversation_ws_router
from app.middleware.logging import RequestLoggingMiddleware
from app.middleware.metrics import MetricsMiddleware, metrics_endpoint

# Setup logging
setup_logging()

# Initialize Sentry
if settings.SENTRY_DSN:
    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        traces_sample_rate=0.1,
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await startup_handler()
    yield
    # Shutdown
    await shutdown_handler()

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    lifespan=lifespan,
)

# Middleware (order matters - first added = last executed)
app.add_middleware(MetricsMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Routers
app.include_router(api_router, prefix="/api")
app.include_router(conversation_ws_router)

# Metrics endpoint
app.add_api_route("/metrics", metrics_endpoint, methods=["GET"])

# Health check
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

### 14.3 Docker Configuration

```dockerfile
# docker/Dockerfile

FROM python:3.12-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Production stage
FROM base as production

COPY . .

# Create non-root user
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

```yaml
# docker/docker-compose.yml

version: '3.8'

services:
  api:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=development
      - POSTGRES_HOST=postgres
      - POSTGRES_PORT=5432
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=english_ai_app
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - SECRET_KEY=your-secret-key-here-change-in-production
    depends_on:
      - postgres
      - redis
    volumes:
      - ..:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  worker:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    environment:
      - ENVIRONMENT=development
      - POSTGRES_HOST=postgres
      - REDIS_HOST=redis
    depends_on:
      - postgres
      - redis
    command: arq app.tasks.worker.WorkerSettings

  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=english_ai_app
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"

volumes:
  postgres_data:
  redis_data:
```

---

## Summary

This document provides a complete technical specification for the backend architecture including:

1. **56 Python libraries** with specific purposes
2. **Complete folder structure** with 80+ files
3. **70+ API endpoints** across 10 categories
4. **20+ database tables** with full schema
5. **Detailed request-response flows**
6. **WebSocket architecture** for real-time communication
7. **Provider-agnostic AI integration**
8. **Background task processing**
9. **Security implementation**
10. **Comprehensive error handling**
11. **Logging and monitoring setup**
12. **Testing strategy**
13. **Production deployment configuration**

This architecture follows professional best practices including:
- Clean Architecture / Hexagonal Architecture
- Repository Pattern for data access
- Dependency Injection
- Provider-agnostic design for flexibility
- Comprehensive logging and monitoring
- Proper error handling
- Security best practices (JWT, password hashing)
- Scalable background task processing
- Container-ready deployment

---

**Next Steps**: Review and approve this architecture, then proceed to implementation of the first module (recommend starting with Auth + User modules).
