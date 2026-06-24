# Database Schema - Quick Reference

> **Database**: PostgreSQL 16
> **Last Updated**: June 16, 2026

---

## Schema Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           DATABASE TABLES (20 Tables)                            │
└─────────────────────────────────────────────────────────────────────────────────┘

USERS & AUTH (5)               CONTENT (5)                 CONVERSATIONS (3)
├── users                      ├── topics                  ├── conversations
├── user_profiles              ├── scenarios               ├── conversation_messages
├── user_preferences           ├── lessons                 └── feedback_reports
├── refresh_tokens             ├── vocabulary_lists
└── device_tokens              └── daily_challenges

SUBSCRIPTIONS (3)              PROGRESS (3)                GAMIFICATION (6)
├── subscription_plans         ├── user_progress           ├── achievements
├── subscriptions              ├── daily_stats             ├── user_achievements
└── payments                   └── skill_history           ├── xp_transactions
                                                           ├── coin_transactions
SYSTEM (3)                                                 ├── user_streaks
├── notifications                                          └── leaderboard_entries
├── audit_logs
└── system_config
```

---

## Table Relationships

```
                                    ┌──────────────┐
                                    │    users     │
                                    └──────┬───────┘
                                           │
           ┌───────────┬───────────┬───────┼───────┬───────────┬───────────┐
           │           │           │       │       │           │           │
           ▼           ▼           ▼       ▼       ▼           ▼           ▼
    ┌────────────┐┌────────────┐┌─────────────┐┌─────────┐┌──────────┐┌───────────┐
    │user_profiles││user_prefs ││subscriptions││conversations││user_progress││user_streaks│
    └────────────┘└────────────┘└─────────────┘└────┬────┘└──────────┘└───────────┘
                                                    │
                                    ┌───────────────┼───────────────┐
                                    │               │               │
                                    ▼               ▼               ▼
                            ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
                            │  messages   │ │  feedback   │ │   topic/    │
                            └─────────────┘ └─────────────┘ │  scenario   │
                                                            └─────────────┘
```

---

## Complete Table Definitions

### 1. USERS & AUTHENTICATION

#### users
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20) UNIQUE,
    password_hash VARCHAR(255),
    google_id VARCHAR(255) UNIQUE,
    apple_id VARCHAR(255) UNIQUE,
    role VARCHAR(20) DEFAULT 'user',        -- user, premium, admin
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    is_banned BOOLEAN DEFAULT false,
    ban_reason TEXT,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### user_profiles
```sql
CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(100),
    display_name VARCHAR(50),
    avatar_url TEXT,
    date_of_birth DATE,
    gender VARCHAR(20),
    native_language VARCHAR(10) DEFAULT 'hi',
    target_level VARCHAR(10) DEFAULT 'B1',
    current_level VARCHAR(10) DEFAULT 'A2',
    learning_goal TEXT,
    daily_goal_minutes INT DEFAULT 10,
    timezone VARCHAR(50) DEFAULT 'Asia/Kolkata',
    country_code VARCHAR(2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### user_preferences
```sql
CREATE TABLE user_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    push_enabled BOOLEAN DEFAULT true,
    email_enabled BOOLEAN DEFAULT true,
    reminder_enabled BOOLEAN DEFAULT true,
    reminder_time TIME DEFAULT '09:00:00',
    theme VARCHAR(20) DEFAULT 'system',
    voice_speed FLOAT DEFAULT 1.0,
    voice_gender VARCHAR(10) DEFAULT 'female',
    auto_play_audio BOOLEAN DEFAULT true,
    show_transcript BOOLEAN DEFAULT true,
    conversation_style VARCHAR(20) DEFAULT 'friendly',
    correction_frequency VARCHAR(20) DEFAULT 'balanced',
    difficulty_adjustment BOOLEAN DEFAULT true,
    public_profile BOOLEAN DEFAULT false,
    show_on_leaderboard BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### refresh_tokens
```sql
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    device_info JSONB,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    revoked_at TIMESTAMPTZ
);
```

#### device_tokens
```sql
CREATE TABLE device_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) NOT NULL,
    platform VARCHAR(20) NOT NULL,          -- ios, android, web
    device_info JSONB,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, token)
);
```

---

### 2. SUBSCRIPTIONS & PAYMENTS

#### subscription_plans
```sql
CREATE TABLE subscription_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) NOT NULL,
    slug VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    price_monthly DECIMAL(10, 2) NOT NULL,
    price_yearly DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    features JSONB NOT NULL DEFAULT '{}',
    conversations_per_day INT DEFAULT 3,    -- -1 for unlimited
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Features JSONB Example:**
```json
{
  "conversations_per_day": 3,
  "topics_access": "limited",
  "detailed_feedback": false,
  "offline_mode": false,
  "priority_support": false,
  "ad_free": false
}
```

#### subscriptions
```sql
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id UUID NOT NULL REFERENCES subscription_plans(id),
    status VARCHAR(20) NOT NULL DEFAULT 'active',  -- active, cancelled, expired, paused, trial
    billing_cycle VARCHAR(20) NOT NULL,            -- monthly, yearly
    starts_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ends_at TIMESTAMPTZ NOT NULL,
    trial_ends_at TIMESTAMPTZ,
    cancelled_at TIMESTAMPTZ,
    provider VARCHAR(20),                          -- razorpay, stripe
    provider_subscription_id VARCHAR(255),
    provider_customer_id VARCHAR(255),
    auto_renew BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### payments
```sql
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES subscriptions(id),
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    status VARCHAR(20) NOT NULL DEFAULT 'pending',  -- pending, completed, failed, refunded
    provider VARCHAR(20) NOT NULL,
    provider_payment_id VARCHAR(255),
    provider_order_id VARCHAR(255),
    invoice_number VARCHAR(50) UNIQUE,
    invoice_url TEXT,
    metadata JSONB DEFAULT '{}',
    paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

### 3. CONTENT

#### topics
```sql
CREATE TABLE topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    icon VARCHAR(50),
    color VARCHAR(7),
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### scenarios
```sql
CREATE TABLE scenarios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL,
    description TEXT,
    difficulty VARCHAR(20) DEFAULT 'intermediate',  -- beginner, intermediate, advanced
    cefr_level VARCHAR(10),
    system_prompt TEXT NOT NULL,
    initial_message TEXT,
    context JSONB DEFAULT '{}',
    sample_prompts JSONB DEFAULT '[]',
    vocabulary JSONB DEFAULT '[]',
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    times_played INT DEFAULT 0,
    avg_rating FLOAT,
    display_order INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(topic_id, slug)
);
```

#### lessons
```sql
CREATE TABLE lessons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id UUID REFERENCES topics(id) ON DELETE SET NULL,
    title VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    content JSONB NOT NULL DEFAULT '{}',
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    cefr_level VARCHAR(10),
    estimated_minutes INT DEFAULT 10,
    prerequisite_lesson_id UUID REFERENCES lessons(id),
    is_premium BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    display_order INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### vocabulary_lists
```sql
CREATE TABLE vocabulary_lists (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    difficulty VARCHAR(20) DEFAULT 'intermediate',
    cefr_level VARCHAR(10),
    words JSONB NOT NULL DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Words JSONB Example:**
```json
[
  {
    "word": "eloquent",
    "pronunciation": "/ˈeləkwənt/",
    "definition": "fluent or persuasive in speaking or writing",
    "example": "She gave an eloquent speech.",
    "audio_url": "https://..."
  }
]
```

#### daily_challenges
```sql
CREATE TABLE daily_challenges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date DATE NOT NULL UNIQUE,
    challenge_type VARCHAR(50) NOT NULL,    -- conversation, vocabulary, pronunciation, quiz
    title VARCHAR(200) NOT NULL,
    description TEXT,
    config JSONB NOT NULL DEFAULT '{}',
    xp_reward INT DEFAULT 50,
    coin_reward INT DEFAULT 10,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

### 4. CONVERSATIONS

#### conversations
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topic_id UUID REFERENCES topics(id) ON DELETE SET NULL,
    scenario_id UUID REFERENCES scenarios(id) ON DELETE SET NULL,
    conversation_type VARCHAR(30) DEFAULT 'free_talk',  -- free_talk, scenario, impromptu, read_aloud, daily_challenge
    session_id VARCHAR(50) NOT NULL UNIQUE,
    status VARCHAR(20) DEFAULT 'active',                -- active, completed, abandoned
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_seconds INT,
    message_count INT DEFAULT 0,
    user_message_count INT DEFAULT 0,
    word_count INT DEFAULT 0,
    overall_score INT,
    pronunciation_score INT,
    grammar_score INT,
    vocabulary_score INT,
    fluency_score INT,
    metadata JSONB DEFAULT '{}',
    user_notes TEXT,
    is_bookmarked BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### conversation_messages
```sql
CREATE TABLE conversation_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,              -- user, assistant, system
    content TEXT NOT NULL,
    audio_url TEXT,
    audio_duration_ms INT,
    transcription_confidence FLOAT,
    original_transcription TEXT,
    sequence_number INT NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    processing_time_ms INT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### feedback_reports
```sql
CREATE TABLE feedback_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    message_id UUID REFERENCES conversation_messages(id) ON DELETE CASCADE,
    feedback_type VARCHAR(30) NOT NULL,     -- message, session_summary
    pronunciation JSONB DEFAULT '{}',
    grammar JSONB DEFAULT '{}',
    vocabulary JSONB DEFAULT '{}',
    fluency JSONB DEFAULT '{}',
    summary JSONB DEFAULT '{}',
    text_feedback TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Pronunciation JSONB Example:**
```json
{
  "score": 85,
  "issues": [
    {
      "word": "thought",
      "expected": "θɔːt",
      "actual": "tɔːt",
      "type": "th_sound"
    }
  ],
  "suggestions": ["Practice the 'th' sound by..."]
}
```

**Summary JSONB Example:**
```json
{
  "overall_score": 84,
  "ielts_band_estimate": 6.5,
  "strengths": ["Good vocabulary", "Clear pronunciation"],
  "areas_to_improve": ["Grammar accuracy", "Reduce filler words"],
  "recommended_topics": ["Business English", "Presentations"],
  "key_corrections": [...]
}
```

---

### 5. PROGRESS & ANALYTICS

#### user_progress
```sql
CREATE TABLE user_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill VARCHAR(30) NOT NULL,             -- overall, pronunciation, grammar, vocabulary, fluency, listening
    score INT DEFAULT 0,
    level VARCHAR(10) DEFAULT 'A1',
    best_score INT DEFAULT 0,
    current_streak INT DEFAULT 0,
    longest_streak INT DEFAULT 0,
    total_sessions INT DEFAULT 0,
    total_practice_minutes INT DEFAULT 0,
    last_practiced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, skill)
);
```

#### daily_stats
```sql
CREATE TABLE daily_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    conversations_count INT DEFAULT 0,
    messages_count INT DEFAULT 0,
    practice_minutes INT DEFAULT 0,
    words_spoken INT DEFAULT 0,
    avg_pronunciation_score INT,
    avg_grammar_score INT,
    avg_vocabulary_score INT,
    avg_fluency_score INT,
    xp_earned INT DEFAULT 0,
    coins_earned INT DEFAULT 0,
    daily_goal_met BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, date)
);
```

#### skill_history
```sql
CREATE TABLE skill_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill VARCHAR(30) NOT NULL,
    score INT NOT NULL,
    conversation_id UUID REFERENCES conversations(id) ON DELETE SET NULL,
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

### 6. GAMIFICATION

#### achievements
```sql
CREATE TABLE achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    icon VARCHAR(50),
    badge_image_url TEXT,
    category VARCHAR(30) NOT NULL,          -- milestone, streak, skill, social, challenge, special
    requirements JSONB NOT NULL DEFAULT '{}',
    xp_reward INT DEFAULT 0,
    coin_reward INT DEFAULT 0,
    rarity VARCHAR(20) DEFAULT 'common',    -- common, rare, epic, legendary
    is_active BOOLEAN DEFAULT true,
    is_secret BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Requirements JSONB Examples:**
```json
{"type": "conversations_count", "value": 10}
{"type": "streak_days", "value": 7}
{"type": "skill_score", "skill": "pronunciation", "value": 90}
```

#### user_achievements
```sql
CREATE TABLE user_achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_id UUID NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    progress INT DEFAULT 0,
    target INT NOT NULL,
    is_completed BOOLEAN DEFAULT false,
    completed_at TIMESTAMPTZ,
    rewards_claimed BOOLEAN DEFAULT false,
    claimed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, achievement_id)
);
```

#### xp_transactions
```sql
CREATE TABLE xp_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount INT NOT NULL,
    source_type VARCHAR(30) NOT NULL,       -- conversation, achievement, daily_bonus, streak_bonus, challenge, referral, admin
    source_id UUID,
    description TEXT,
    balance_after INT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### coin_transactions
```sql
CREATE TABLE coin_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount INT NOT NULL,
    transaction_type VARCHAR(30) NOT NULL,  -- earned, spent, purchased, bonus, refund, admin
    source_type VARCHAR(30),
    source_id UUID,
    description TEXT,
    balance_after INT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### user_streaks
```sql
CREATE TABLE user_streaks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    current_streak INT DEFAULT 0,
    longest_streak INT DEFAULT 0,
    last_activity_date DATE,
    streak_start_date DATE,
    freeze_count INT DEFAULT 0,
    freeze_used_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### leaderboard_entries
```sql
CREATE TABLE leaderboard_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    leaderboard_type VARCHAR(30) NOT NULL,  -- weekly, monthly, all_time
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    score INT DEFAULT 0,
    rank INT,
    display_name VARCHAR(50),
    avatar_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, leaderboard_type, period_start)
);
```

---

### 7. SYSTEM

#### notifications
```sql
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    body TEXT NOT NULL,
    notification_type VARCHAR(30) NOT NULL,  -- achievement, streak, reminder, promotion, system, social, challenge
    action_url TEXT,
    action_data JSONB DEFAULT '{}',
    is_read BOOLEAN DEFAULT false,
    read_at TIMESTAMPTZ,
    push_sent BOOLEAN DEFAULT false,
    push_sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### audit_logs
```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### system_config
```sql
CREATE TABLE system_config (
    key VARCHAR(100) PRIMARY KEY,
    value JSONB NOT NULL,
    description TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## Indexes Summary

```sql
-- Users & Auth
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_google_id ON users(google_id);
CREATE INDEX idx_users_created_at ON users(created_at);
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);
CREATE INDEX idx_device_tokens_user_id ON device_tokens(user_id);

-- Subscriptions
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_ends_at ON subscriptions(ends_at);
CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_created_at ON payments(created_at);

-- Content
CREATE INDEX idx_topics_slug ON topics(slug);
CREATE INDEX idx_topics_is_active ON topics(is_active);
CREATE INDEX idx_scenarios_topic_id ON scenarios(topic_id);
CREATE INDEX idx_scenarios_difficulty ON scenarios(difficulty);
CREATE INDEX idx_scenarios_is_active ON scenarios(is_active);
CREATE INDEX idx_lessons_topic_id ON lessons(topic_id);
CREATE INDEX idx_lessons_slug ON lessons(slug);
CREATE INDEX idx_daily_challenges_date ON daily_challenges(date);

-- Conversations
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_session_id ON conversations(session_id);
CREATE INDEX idx_conversations_status ON conversations(status);
CREATE INDEX idx_conversations_created_at ON conversations(created_at);
CREATE INDEX idx_conversations_user_id_created_at ON conversations(user_id, created_at DESC);
CREATE INDEX idx_conversation_messages_conversation_id ON conversation_messages(conversation_id);
CREATE INDEX idx_conversation_messages_sequence ON conversation_messages(conversation_id, sequence_number);
CREATE INDEX idx_feedback_reports_conversation_id ON feedback_reports(conversation_id);
CREATE INDEX idx_feedback_reports_message_id ON feedback_reports(message_id);

-- Progress
CREATE INDEX idx_user_progress_user_id ON user_progress(user_id);
CREATE INDEX idx_daily_stats_user_id_date ON daily_stats(user_id, date DESC);
CREATE INDEX idx_skill_history_user_id ON skill_history(user_id);
CREATE INDEX idx_skill_history_recorded_at ON skill_history(user_id, recorded_at DESC);

-- Gamification
CREATE INDEX idx_user_achievements_user_id ON user_achievements(user_id);
CREATE INDEX idx_xp_transactions_user_id ON xp_transactions(user_id);
CREATE INDEX idx_xp_transactions_created_at ON xp_transactions(user_id, created_at DESC);
CREATE INDEX idx_coin_transactions_user_id ON coin_transactions(user_id);
CREATE INDEX idx_leaderboard_entries_type_period ON leaderboard_entries(leaderboard_type, period_start);
CREATE INDEX idx_leaderboard_entries_rank ON leaderboard_entries(leaderboard_type, period_start, rank);

-- Notifications
CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = false;
CREATE INDEX idx_notifications_created_at ON notifications(user_id, created_at DESC);

-- Audit
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

-- Full-text search
CREATE INDEX idx_topics_search ON topics USING GIN (to_tsvector('english', name || ' ' || COALESCE(description, '')));
CREATE INDEX idx_scenarios_search ON scenarios USING GIN (to_tsvector('english', name || ' ' || COALESCE(description, '')));
CREATE INDEX idx_lessons_search ON lessons USING GIN (to_tsvector('english', title || ' ' || COALESCE(description, '')));
```

---

## Migration Order

When setting up the database, create tables in this order to respect foreign key dependencies:

1. `users`
2. `user_profiles`, `user_preferences`, `refresh_tokens`, `device_tokens`
3. `subscription_plans`
4. `subscriptions`, `payments`
5. `topics`
6. `scenarios`, `lessons`, `vocabulary_lists`, `daily_challenges`
7. `conversations`
8. `conversation_messages`, `feedback_reports`
9. `user_progress`, `daily_stats`, `skill_history`
10. `achievements`
11. `user_achievements`, `xp_transactions`, `coin_transactions`, `user_streaks`, `leaderboard_entries`
12. `notifications`, `audit_logs`, `system_config`
