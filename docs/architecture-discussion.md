# English AI Communication App - Architecture Discussion

## Project Overview

**Goal**: Build a production-ready, scalable AI-powered English communication practice app similar to [MySivi](https://www.mysivi.ai/) and [Stimuler](https://stimuler.tech/).

**Target Users**: General learners wanting casual English practice

**Key Differentiator**: High-quality AI conversation with real-time feedback, low latency voice interactions

---

## Market Context

### Existing Players
- **MySivi**: 10M+ downloads, AI teacher "Arya", co-learner calls, scenario-based learning
- **Stimuler**: 8M+ downloads, AI coach "Sarah", impromptu speaking, IELTS focus, Google Play Best AI App 2023

### Market Opportunity
- ~1.5 billion English learners globally
- Conversational practice is the hardest skill to develop without native speakers
- AI has matured enough to provide genuinely useful conversation partners
- Large demand in India, Southeast Asia, Latin America

---

## Complete Feature Set

### 1. Core Conversation Engine

| Feature | Description |
|---------|-------------|
| **Free Talk** | Open-ended conversation with AI on any topic |
| **Scenario Practice** | Job interviews, presentations, customer service, travel, shopping, restaurant ordering |
| **Impromptu Speaking** | Get a random topic, speak for 60-120 seconds, get instant feedback |
| **Read Aloud** | Practice pronunciation with given passages |
| **Shadowing** | Listen to native speech, repeat and compare |

### 2. Feedback & Assessment System

| Feature | Description |
|---------|-------------|
| **Pronunciation Scoring** | Word-level pronunciation accuracy with phoneme breakdown |
| **Grammar Analysis** | Real-time grammar error detection with explanations |
| **Vocabulary Richness** | Track vocabulary usage, suggest upgrades (basic → advanced words) |
| **Fluency Metrics** | Speaking pace, filler words (um, uh), pause patterns |
| **IELTS/TOEFL Band Estimation** | Map performance to standardized test scores |
| **Sentence-level Corrections** | Show what user said vs. correct version |

### 3. Personalized Learning

| Feature | Description |
|---------|-------------|
| **Initial Assessment** | Onboarding test to determine level (A1-C2) |
| **Adaptive Difficulty** | AI adjusts complexity based on performance |
| **Weakness Targeting** | Focus sessions on identified problem areas |
| **Learning Path** | Structured curriculum with milestones |
| **Native Language Support** | Explanations in Hindi, Tamil, Telugu, etc. |

### 4. Content Library

| Category | Examples |
|----------|----------|
| **Daily Life** | Morning routines, family, hobbies, food, travel |
| **Professional** | Job interviews, meetings, presentations, emails |
| **Academic** | IELTS speaking topics, debate topics, opinions |
| **Social** | Small talk, making friends, cultural discussions |
| **Situational** | Airport, hospital, bank, restaurant, hotel |

### 5. Gamification & Engagement

| Feature | Description |
|---------|-------------|
| **Daily Streaks** | Maintain consecutive days of practice |
| **XP System** | Earn points for completing activities |
| **Achievements/Badges** | Unlock for milestones |
| **Leaderboards** | Weekly/monthly rankings |
| **Daily Challenges** | Special tasks with bonus rewards |
| **Coins/Currency** | Earn and spend on premium features |

### 6. Social Features

| Feature | Description |
|---------|-------------|
| **Co-learner Calls** | Match with other learners for peer practice |
| **Community Forum** | Discussion boards, Q&A |
| **Progress Sharing** | Share achievements on social media |
| **Study Groups** | Form or join learning groups |

### 7. Progress & Analytics

| Feature | Description |
|---------|-------------|
| **Session Summary** | After each conversation: transcript, corrections, scores |
| **Weekly Reports** | Email/push summary of progress |
| **Historical Charts** | Visualize improvement over time |
| **Detailed Breakdowns** | Pronunciation, grammar, vocabulary trends |

### 8. Monetization (Premium Tiers)

| Tier | Features |
|------|----------|
| **Free** | 3 conversations/day, basic feedback, limited topics |
| **Pro** | Unlimited conversations, all topics, detailed analytics, no ads |
| **Premium** | Everything + human tutor sessions, priority support, offline mode |

---

## Technology Stack (Decided)

### Frontend
- **Framework**: Flutter (cross-platform iOS/Android)
- **State Management**: Riverpod or BLoC
- **Audio**: flutter_sound + Opus encoding
- **Networking**: WebSocket for real-time, Dio for REST

### Backend
- **API Framework**: FastAPI (Python)
- **Real-time**: WebSocket (native FastAPI support)
- **Orchestration**: LangChain agents / LangGraph (provider-agnostic design)

### AI Services (Provider-Agnostic Design)
- **STT**: Deepgram (primary), Whisper/Azure (fallback)
- **LLM**: GPT-4o (primary), Claude/Azure OpenAI (fallback)
- **TTS**: ElevenLabs (primary), Azure Neural TTS (fallback)
- **Pronunciation**: Azure Speech SDK

### Database
- **Primary**: PostgreSQL (with JSONB for flexible data)
- **Cache/Sessions**: Redis
- **File Storage**: S3/Cloud Storage

### Infrastructure
- **Cloud**: AWS (Mumbai region for India)
- **Container Orchestration**: Kubernetes (EKS)
- **CI/CD**: GitHub Actions
- **IaC**: Terraform

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                                    COMPLETE SYSTEM                                   │
└─────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────┐     ┌──────────────────────────────────────┐
│         CLIENT LAYER                 │     │         EDGE LAYER                   │
│                                      │     │                                      │
│  ┌────────────┐  ┌────────────┐     │     │  ┌────────────────────────────────┐  │
│  │ Flutter    │  │ Flutter    │     │     │  │        CDN (CloudFront)        │  │
│  │ iOS App    │  │ Android    │     │     │  │  - Static assets               │  │
│  │            │  │ App        │     │     │  │  - Audio file caching          │  │
│  └────────────┘  └────────────┘     │     │  │  - Global edge locations       │  │
│                                      │     │  └────────────────────────────────┘  │
│  ┌────────────────────────────────┐ │     │                                      │
│  │      On-Device Processing      │ │     │  ┌────────────────────────────────┐  │
│  │  - Voice Activity Detection    │ │     │  │     API Gateway (Kong)         │  │
│  │  - Noise Suppression           │ │     │  │  - Authentication              │  │
│  │  - Audio Encoding (Opus)       │ │     │  │  - Rate limiting               │  │
│  │  - Local caching               │ │     │  │  - Request routing             │  │
│  └────────────────────────────────┘ │     │  │  - SSL termination             │  │
│                                      │     │  └────────────────────────────────┘  │
└──────────────────────────────────────┘     └──────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              BACKEND SERVICES LAYER                                   │
├──────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐          │
│  │   Auth Service      │  │   User Service      │  │  Content Service    │          │
│  │                     │  │                     │  │                     │          │
│  │ - JWT tokens        │  │ - User profiles     │  │ - Topics/Scenarios  │          │
│  │ - OAuth (Google,    │  │ - Preferences       │  │ - Lessons           │          │
│  │   Apple, Phone)     │  │ - Subscription      │  │ - Vocabulary lists  │          │
│  │ - Session mgmt      │  │ - Learning history  │  │ - Prompts/Scripts   │          │
│  └─────────────────────┘  └─────────────────────┘  └─────────────────────┘          │
│                                                                                      │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐          │
│  │ Gamification Svc    │  │  Analytics Service  │  │  Notification Svc   │          │
│  │                     │  │                     │  │                     │          │
│  │ - XP/Coins          │  │ - Session logs      │  │ - Push (FCM/APNs)   │          │
│  │ - Achievements      │  │ - Progress tracking │  │ - Email             │          │
│  │ - Leaderboards      │  │ - Reports           │  │ - In-app            │          │
│  │ - Streaks           │  │ - Dashboards        │  │ - Reminders         │          │
│  └─────────────────────┘  └─────────────────────┘  └─────────────────────┘          │
│                                                                                      │
│  ┌─────────────────────┐  ┌─────────────────────┐                                   │
│  │  Payment Service    │  │  Matching Service   │                                   │
│  │                     │  │  (Co-learner)       │                                   │
│  │ - Razorpay/Stripe   │  │                     │                                   │
│  │ - Subscription mgmt │  │ - User matching     │                                   │
│  │ - Invoice           │  │ - WebRTC signaling  │                                   │
│  └─────────────────────┘  └─────────────────────┘                                   │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────────┐
│                         REAL-TIME CONVERSATION ENGINE                                 │
│                              (THE CORE - Most Critical)                               │
├──────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌────────────────────────────────────────────────────────────────────────────────┐ │
│  │                        WebSocket Gateway                                        │ │
│  │                   (Handles persistent connections)                              │ │
│  └───────────────────────────────────┬────────────────────────────────────────────┘ │
│                                      │                                               │
│         ┌────────────────────────────┼────────────────────────┐                     │
│         │                            │                        │                     │
│         ▼                            ▼                        ▼                     │
│  ┌─────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐             │
│  │ Session Manager │  │ Conversation        │  │ Feedback            │             │
│  │                 │  │ Orchestrator        │  │ Generator           │             │
│  │ - Active        │  │ (LangGraph)         │  │                     │             │
│  │   sessions      │  │                     │  │ - Async feedback    │             │
│  │ - Context       │  │ - State machine     │  │ - Queued analysis   │             │
│  │   storage       │  │ - Conversation flow │  │ - Report generation │             │
│  │ - Reconnection  │  │ - Memory management │  │                     │             │
│  └─────────────────┘  └─────────────────────┘  └─────────────────────┘             │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────────┐
│                              AI/ML SERVICES LAYER                                     │
├──────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌──────────────────────────────────────────────────────────────────────────────┐   │
│  │                    SPEECH PIPELINE (Real-time) - Provider Agnostic           │   │
│  │                                                                               │   │
│  │   ┌─────────────┐      ┌─────────────┐      ┌─────────────┐                  │   │
│  │   │   STT       │ ──── │    LLM      │ ──── │    TTS      │                  │   │
│  │   │  Interface  │      │  Interface  │      │  Interface  │                  │   │
│  │   │             │      │             │      │             │                  │   │
│  │   │ Providers:  │      │ Providers:  │      │ Providers:  │                  │   │
│  │   │ - Deepgram  │      │ - OpenAI    │      │ - ElevenLabs│                  │   │
│  │   │ - Whisper   │      │ - Claude    │      │ - Azure TTS │                  │   │
│  │   │ - Azure     │      │ - Azure     │      │ - Google    │                  │   │
│  │   │ - Google    │      │ - Gemini    │      │ - PlayHT    │                  │   │
│  │   └─────────────┘      └─────────────┘      └─────────────┘                  │   │
│  │                                                                               │   │
│  └──────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                      │
│  ┌──────────────────────────────────────────────────────────────────────────────┐   │
│  │                      ASSESSMENT PIPELINE (Async)                              │   │
│  │                                                                               │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ │   │
│  │  │Pronunciation│ │ Grammar   │ │ Fluency   │ │ Vocabulary │ │ IELTS      │ │   │
│  │  │ Assessor   │ │ Checker   │ │ Analyzer  │ │ Scorer     │ │ Estimator  │ │   │
│  │  └────────────┘ └────────────┘ └────────────┘ └────────────┘ └────────────┘ │   │
│  │                                                                               │   │
│  └──────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────────┐
│                                 DATA LAYER                                            │
├──────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌───────────────────────────────────┐  ┌─────────────────┐  ┌─────────────────┐   │
│  │          PostgreSQL               │  │     Redis       │  │   S3/Blob       │   │
│  │                                   │  │                 │  │                 │   │
│  │ - Users & Profiles                │  │ - Sessions      │  │ - Audio files   │   │
│  │ - Subscriptions & Payments        │  │ - Cache         │  │ - TTS Cache     │   │
│  │ - Content (Topics, Scenarios)     │  │ - Rate limits   │  │ - User uploads  │   │
│  │ - Progress & Analytics            │  │ - Leaderboards  │  │ - Reports PDF   │   │
│  │ - Conversations (JSONB)           │  │ - Pub/Sub       │  │                 │   │
│  │ - Feedback & Transcripts (JSONB)  │  │                 │  │                 │   │
│  │ - Gamification                    │  │                 │  │                 │   │
│  └───────────────────────────────────┘  └─────────────────┘  └─────────────────┘   │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────────────┐
│                            MESSAGE QUEUE / EVENT BUS                                  │
├──────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────────┐    │
│  │                       Redis Streams / Kafka (if needed)                      │    │
│  │                                                                              │    │
│  │   Channels:                                                                  │    │
│  │   - assessment:process       (Trigger async analysis)                       │    │
│  │   - feedback:generate        (Assessment pipeline)                          │    │
│  │   - analytics:events         (User activity tracking)                       │    │
│  │   - notifications:send       (Push/Email triggers)                          │    │
│  │                                                                              │    │
│  └─────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                      │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

---

## Real-Time Conversation Flow

### Critical Path: Voice Conversation (Target: < 1.5 seconds latency)

```
┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌───────┐
│ Flutter │  │  WS     │  │   STT   │  │LangGraph│  │   LLM   │  │   TTS   │  │Flutter│
│  (Mic)  │  │ Gateway │  │ Service │  │Orchestr │  │ Service │  │ Service │  │(Speak)│
└────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘  └───┬───┘
     │            │            │            │            │            │           │
     │ ══════════════════════ USER SPEAKS ══════════════════════════════════════ │
     │            │            │            │            │            │           │
     │ 1. Audio   │            │            │            │            │           │
     │ Chunks     │            │            │            │            │           │
     │ (20ms Opus)│            │            │            │            │           │
     │───────────>│            │            │            │            │           │
     │            │ 2. Stream  │            │            │            │           │
     │            │    Audio   │            │            │            │           │
     │            │───────────>│            │            │            │           │
     │            │            │ 3. Partial │            │            │           │
     │            │            │ Transcript │            │            │           │
     │            │            │ (streaming)│            │            │           │
     │            │<───────────│            │            │            │           │
     │ [Show      │            │            │            │            │           │
     │  partial   │            │            │            │            │           │
     │  text]     │            │            │            │            │           │
     │<───────────│            │            │            │            │           │
     │            │            │            │            │            │           │
     │ ══════════════════════ USER STOPS (VAD detects silence) ════════════════ │
     │            │            │            │            │            │           │
     │            │            │ 4. Final   │            │            │           │
     │            │            │ Transcript │            │            │           │
     │            │            │───────────>│            │            │           │
     │            │            │            │ 5. Build   │            │           │
     │            │            │            │    Prompt  │            │           │
     │            │            │            │ + Context  │            │           │
     │            │            │            │───────────>│            │           │
     │            │            │            │            │ 6. Stream  │           │
     │            │            │            │            │ Response   │           │
     │            │            │            │            │ Tokens     │           │
     │            │            │            │<───────────│            │           │
     │            │            │            │ 7. Stream  │            │           │
     │            │            │            │ to TTS     │            │           │
     │            │            │            │───────────────────────>│           │
     │            │            │            │            │            │ 8. Stream │
     │            │            │            │            │            │    Audio  │
     │            │<───────────────────────────────────────────────────          │
     │ 9. Play    │            │            │            │            │           │
     │    Audio   │            │            │            │            │           │
     │<───────────│            │            │            │            │           │
     │            │            │            │            │            │           │───>
     │            │            │            │            │            │           │PLAY

LATENCY BREAKDOWN:
├── User speaks + VAD detection:     ~200ms (on-device)
├── Audio to server:                 ~50ms  (depends on network)
├── STT processing:                  ~150ms (streaming)
├── LLM first token:                 ~300ms (streaming)
├── TTS first audio:                 ~200ms (streaming)
├── Audio back to device:            ~50ms
└── TOTAL:                           ~950ms (target < 1500ms) ✓
```

---

## Latency Optimization Strategies

### 1. On-Device Processing
- Voice Activity Detection (VAD) - don't send silence
- Opus encoding (10x smaller than raw audio)
- Pre-warm WebSocket connections on app open

### 2. Streaming Everything
- Stream audio chunks as user speaks
- Stream STT transcription in real-time
- Stream LLM tokens as they generate
- Stream TTS audio as it generates

### 3. Connection Optimization
- Keep-alive connections to all AI services
- Connection pooling
- Regional deployment (AWS Mumbai for India)

### 4. Caching
- TTS cache for common phrases
- User context caching in Redis
- CDN for static content

---

## Provider-Agnostic AI Design

All AI services will be abstracted behind interfaces:

```python
# Abstract interfaces for easy provider switching
class STTProvider(ABC):
    async def transcribe_stream(self, audio_stream) -> AsyncIterator[str]: ...

class LLMProvider(ABC):
    async def generate_stream(self, messages, context) -> AsyncIterator[str]: ...

class TTSProvider(ABC):
    async def synthesize_stream(self, text) -> AsyncIterator[bytes]: ...
```

This allows switching providers via configuration without code changes.

---

## Database Decision: PostgreSQL Only

Using PostgreSQL with JSONB for all data storage:

### Structured Data (Regular Tables)
- Users, profiles, authentication
- Subscriptions, payments
- Content (topics, scenarios, lessons)
- Gamification (XP, achievements, leaderboards)

### Flexible Data (JSONB Columns)
- Conversation transcripts
- Feedback reports
- Assessment results
- User preferences

### Why PostgreSQL Only
1. **Simplicity**: One database to manage, backup, scale
2. **JSONB Performance**: PostgreSQL JSONB is highly optimized with indexing
3. **ACID Compliance**: Strong consistency for all data
4. **Mature Tooling**: Excellent ORMs, migration tools, monitoring

---

## Next Steps - Deep Dive Topics

1. **Flutter App Architecture** - Folder structure, state management, audio handling
2. **FastAPI Backend** - Service structure, WebSocket implementation
3. **LangGraph Orchestration** - Conversation state machine, memory management
4. **AI Service Layer** - Provider-agnostic interfaces, streaming implementation
5. **Database Schema** - PostgreSQL tables and JSONB structures
6. **Infrastructure** - Kubernetes setup, deployment pipeline

---

## Document History

- **Created**: June 16, 2026
- **Purpose**: Architecture discussion and decision documentation
- **Status**: Planning phase
