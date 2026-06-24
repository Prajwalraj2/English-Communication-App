# UI/UX Design - Complete Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026
> **Design System**: Modern, Minimal, Friendly

---

## Table of Contents

1. [Design Philosophy](#1-design-philosophy)
2. [Visual Identity](#2-visual-identity)
3. [Screen Designs](#3-screen-designs)
4. [Component Library](#4-component-library)
5. [Micro-Interactions & Animations](#5-micro-interactions--animations)
6. [User Flows](#6-user-flows)
7. [Accessibility](#7-accessibility)
8. [Dark Mode](#8-dark-mode)

---

## 1. Design Philosophy

### 1.1 Core Principles

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           DESIGN PRINCIPLES                                      │
└─────────────────────────────────────────────────────────────────────────────────┘

    ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
    │                 │     │                 │     │                 │
    │   ENCOURAGING   │     │    MINIMAL      │     │   ACCESSIBLE    │
    │                 │     │                 │     │                 │
    │  Learning can   │     │  Clean UI that  │     │  Easy for all   │
    │  be stressful.  │     │  doesn't over-  │     │  English levels │
    │  UI should feel │     │  whelm. Focus   │     │  to understand  │
    │  supportive,    │     │  on one action  │     │  and navigate.  │
    │  not judgmental │     │  at a time.     │     │                 │
    │                 │     │                 │     │                 │
    └─────────────────┘     └─────────────────┘     └─────────────────┘

    ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
    │                 │     │                 │     │                 │
    │   DELIGHTFUL    │     │   TRUSTWORTHY   │     │    FAST         │
    │                 │     │                 │     │                 │
    │  Subtle anima-  │     │  Professional   │     │  No waiting.    │
    │  tions, rewards │     │  feel. Users    │     │  Instant feed-  │
    │  and celebra-   │     │  trust AI with  │     │  back. Smooth   │
    │  tions for      │     │  their learning │     │  60fps anima-   │
    │  achievements.  │     │  journey.       │     │  tions.         │
    │                 │     │                 │     │                 │
    └─────────────────┘     └─────────────────┘     └─────────────────┘
```

### 1.2 Target Emotion

```
What users should FEEL:

😌 Comfortable    - "I can make mistakes here, no one is judging"
💪 Empowered      - "I can see myself improving"
🎯 Focused        - "I know exactly what to do next"
🎉 Celebrated     - "My efforts are recognized"
🤝 Supported      - "The AI is my patient practice partner"
```

### 1.3 Visual Mood Board

```
MOOD: Modern • Friendly • Clean • Professional

Inspiration:
├── Duolingo       → Gamification, celebrations, streaks
├── Headspace      → Calm colors, friendly illustrations
├── Notion         → Clean typography, minimal UI
├── Linear         → Smooth animations, professional feel
└── Spotify        → Dark mode, vibrant accents
```

---

## 2. Visual Identity

### 2.1 Color Palette

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              COLOR SYSTEM                                        │
└─────────────────────────────────────────────────────────────────────────────────┘

PRIMARY COLORS
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │
│  PRIMARY   │  │   LIGHT    │  │    DARK    │
│  #6366F1   │  │  #818CF8   │  │  #4F46E5   │
│            │  │            │  │            │
│  Indigo    │  │  Hover     │  │  Pressed   │
└────────────┘  └────────────┘  └────────────┘

SECONDARY COLORS
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │
│ SECONDARY  │  │   ACCENT   │  │   SUCCESS  │
│  #10B981   │  │  #F59E0B   │  │  #22C55E   │
│            │  │            │  │            │
│  Emerald   │  │   Amber    │  │   Green    │
└────────────┘  └────────────┘  └────────────┘

FEEDBACK COLORS
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │  │            │
│  SUCCESS   │  │  WARNING   │  │   ERROR    │  │    INFO    │
│  #22C55E   │  │  #F59E0B   │  │  #EF4444   │  │  #3B82F6   │
│            │  │            │  │            │  │            │
└────────────┘  └────────────┘  └────────────┘  └────────────┘

SKILL COLORS (Consistent across app)
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │  │            │
│PRONUNCIATION│ │  GRAMMAR   │  │ VOCABULARY │  │  FLUENCY   │
│  #8B5CF6   │  │  #06B6D4   │  │  #F97316   │  │  #EC4899   │
│            │  │            │  │            │  │            │
│   Purple   │  │    Cyan    │  │   Orange   │  │    Pink    │
└────────────┘  └────────────┘  └────────────┘  └────────────┘

NEUTRALS (Light Mode)
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
│ Background │  │  Surface   │  │   Border   │  │Text Primary│  │Text Second │
│  #F8FAFC   │  │  #FFFFFF   │  │  #E2E8F0   │  │  #1E293B   │  │  #64748B   │
│            │  │            │  │            │  │            │  │            │
│  Slate-50  │  │   White    │  │  Slate-200 │  │  Slate-800 │  │  Slate-500 │
└────────────┘  └────────────┘  └────────────┘  └────────────┘  └────────────┘
```

### 2.2 Typography

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              TYPOGRAPHY SCALE                                    │
└─────────────────────────────────────────────────────────────────────────────────┘

FONT FAMILY: Inter (Google Fonts)
─────────────────────────────────

Display Large    32px / Bold / 1.2 line-height
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Welcome Back!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Headline Large   24px / Bold / 1.3 line-height
────────────────────────────────────────────
Your Progress This Week
────────────────────────────────────────────

Headline Medium  20px / Semibold / 1.3 line-height
──────────────────────────────────────────
Start Practicing
──────────────────────────────────────────

Headline Small   18px / Semibold / 1.4 line-height
────────────────────────────────────────
Recent Conversations
────────────────────────────────────────

Body Large       16px / Regular / 1.5 line-height
────────────────────────────────────────────────────
Practice speaking English with AI and get instant
feedback on pronunciation and grammar.
────────────────────────────────────────────────────

Body Medium      14px / Regular / 1.5 line-height
─────────────────────────────────────────────
Complete your daily goal to maintain streak
─────────────────────────────────────────────

Body Small       12px / Regular / 1.5 line-height
───────────────────────────────────────
5 minutes ago • Job Interview
───────────────────────────────────────

Label Large      14px / Medium / 1.4 line-height
─────────────────────────────────────────────
EMAIL ADDRESS
─────────────────────────────────────────────

Label Small      11px / Medium / 1.4 / 0.5 letter-spacing
────────────────────────────────────
PRONUNCIATION SCORE
────────────────────────────────────
```

### 2.3 Spacing System

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                               SPACING SCALE                                      │
└─────────────────────────────────────────────────────────────────────────────────┘

4px  ──  xs    │▌          Tiny gaps, icon padding
8px  ──  sm    │▌▌         Small gaps, between related items
16px ──  md    │▌▌▌▌       Standard spacing, card padding
24px ──  lg    │▌▌▌▌▌▌     Section spacing
32px ──  xl    │▌▌▌▌▌▌▌▌   Large section gaps
48px ──  2xl   │▌▌▌▌▌▌▌▌▌▌▌▌  Major sections
64px ──  3xl   │▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌▌  Screen-level spacing

SCREEN PADDING
─────────────────────────────────────────────
│← 16px →│                        │← 16px →│
│        │      Content Area      │        │
│        │                        │        │

CARD PADDING
─────────────────────────────────────────────
┌────────────────────────────────────────────┐
│                                            │
│   16px padding all around                  │
│                                            │
│   Card content here                        │
│                                            │
└────────────────────────────────────────────┘
```

### 2.4 Border Radius

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              BORDER RADIUS                                       │
└─────────────────────────────────────────────────────────────────────────────────┘

8px   ── sm    ┌──────────┐     Small cards, inputs
               │          │
               └──────────┘

12px  ── md    ┌────────────┐   Standard cards, buttons
               │            │
               └────────────┘

16px  ── lg    ┌──────────────┐  Large cards, modals
               │              │
               └──────────────┘

24px  ── xl    ┌────────────────┐  Bottom sheets
               │                │
               └────────────────┘

999px ── full  ╭────────────────╮  Pills, avatars, FAB
               │                │
               ╰────────────────╯
```

### 2.5 Shadows

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 SHADOWS                                          │
└─────────────────────────────────────────────────────────────────────────────────┘

Small (Cards, Buttons)
───────────────────────
box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05)

┌────────────────────────────────┐
│                                │ ░
│       Subtle elevation         │ ░
│                                │
└────────────────────────────────┘


Medium (Dropdowns, Popovers)
────────────────────────────
box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07)

┌────────────────────────────────┐
│                                │ ░░
│      Noticeable elevation      │ ░░
│                                │ ░
└────────────────────────────────┘


Large (Modals, Bottom Sheets)
─────────────────────────────
box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1)

┌────────────────────────────────┐
│                                │ ░░░
│       Strong elevation         │ ░░░
│                                │ ░░
└────────────────────────────────┘ ░
```

---

## 3. Screen Designs

### 3.1 Splash Screen

```
┌─────────────────────────────────────────┐
│                                         │
│                                         │
│                                         │
│                                         │
│                                         │
│             ┌─────────────┐             │
│             │             │             │
│             │    LOGO     │             │
│             │     💬      │             │
│             │             │             │
│             └─────────────┘             │
│                                         │
│              SpeakEasy                  │
│                                         │
│        Master English with AI           │
│                                         │
│                                         │
│                  ◌                      │
│              (loading)                  │
│                                         │
│                                         │
│                                         │
│                                         │
└─────────────────────────────────────────┘

Background: Gradient Primary (#6366F1 → #4F46E5)
Logo: White
Text: White
Loader: White circular spinner
```

### 3.2 Onboarding Screens

```
SCREEN 1/3: Welcome
┌─────────────────────────────────────────┐
│                                         │
│                                         │
│         ┌───────────────────────┐       │
│         │                       │       │
│         │    [Illustration]     │       │
│         │                       │       │
│         │   Person talking to   │       │
│         │   friendly AI avatar  │       │
│         │                       │       │
│         └───────────────────────┘       │
│                                         │
│                                         │
│        Practice English Anytime         │
│                                         │
│    Talk to your AI coach 24/7. No       │
│    scheduling, no judgment, just        │
│    practice.                            │
│                                         │
│                                         │
│               ● ○ ○                     │
│                                         │
│    ┌─────────────────────────────────┐  │
│    │           Continue              │  │
│    └─────────────────────────────────┘  │
│                                         │
│              Skip for now               │
│                                         │
└─────────────────────────────────────────┘

SCREEN 2/3: Features
┌─────────────────────────────────────────┐
│         ┌───────────────────────┐       │
│         │    [Illustration]     │       │
│         │   Feedback bubbles    │       │
│         └───────────────────────┘       │
│                                         │
│        Get Instant Feedback             │
│                                         │
│    Pronunciation, grammar, vocabulary   │
│    - get detailed feedback after        │
│    every message.                       │
│                                         │
│               ○ ● ○                     │
│                                         │
│    ┌─────────────────────────────────┐  │
│    │           Continue              │  │
│    └─────────────────────────────────┘  │
└─────────────────────────────────────────┘

SCREEN 3/3: Get Started
┌─────────────────────────────────────────┐
│         ┌───────────────────────┐       │
│         │    [Illustration]     │       │
│         │   Trophy, stars       │       │
│         └───────────────────────┘       │
│                                         │
│          Track Your Progress            │
│                                         │
│    Build streaks, earn achievements,    │
│    and watch your English improve       │
│    over time.                           │
│                                         │
│               ○ ○ ●                     │
│                                         │
│    ┌─────────────────────────────────┐  │
│    │          Get Started            │  │
│    └─────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### 3.3 Login Screen

```
┌─────────────────────────────────────────┐
│  ←                                      │
│                                         │
│                                         │
│                                         │
│         Welcome Back! 👋                │
│                                         │
│     Login to continue your learning     │
│     journey                             │
│                                         │
│                                         │
│  EMAIL                                  │
│  ┌───────────────────────────────────┐  │
│  │ ✉️  you@example.com               │  │
│  └───────────────────────────────────┘  │
│                                         │
│  PASSWORD                               │
│  ┌───────────────────────────────────┐  │
│  │ 🔒  ••••••••               👁️    │  │
│  └───────────────────────────────────┘  │
│                                         │
│                    Forgot Password?     │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │            Login                  │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ─────────── or continue with ──────────│
│                                         │
│  ┌─────────────┐    ┌─────────────┐    │
│  │   Google    │    │    Apple    │    │
│  └─────────────┘    └─────────────┘    │
│                                         │
│                                         │
│     Don't have an account? Register     │
│                                         │
└─────────────────────────────────────────┘

Colors:
- Background: #F8FAFC (light gray)
- Cards/Inputs: #FFFFFF with #E2E8F0 border
- Primary Button: #6366F1
- Social Buttons: White with border
```

### 3.4 Home Screen

```
┌─────────────────────────────────────────┐
│                                         │
│  Good Morning 👋                        │
│  Prajwal                                │
│                                         │
├─────────────────────────────────────────┤
│                                         │
│  ┌─────────────────┐ ┌─────────────────┐│
│  │ 🔥              │ │                 ││
│  │                 │ │  Today's Goal   ││
│  │      7          │ │                 ││
│  │                 │ │  ████████░░ 8m  ││
│  │  Day Streak     │ │  of 10 min      ││
│  │                 │ │                 ││
│  │  (gradient      │ │  ✓ Keep going!  ││
│  │   amber card)   │ │                 ││
│  └─────────────────┘ └─────────────────┘│
│                                         │
│  Start Practicing                       │
│  ─────────────────────────────────────  │
│                                         │
│  ┌──────────┐┌──────────┐┌──────────┐  │
│  │    💬    ││    📋    ││    🏆    │  │
│  │          ││          ││          │  │
│  │Free Talk ││Scenarios ││Challenge │  │
│  │          ││          ││          │  │
│  │(primary  ││(secondary││(amber    │  │
│  │  tint)   ││  tint)   ││  tint)   │  │
│  └──────────┘└──────────┘└──────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  🎯 Daily Challenge               │  │
│  │                                   │  │
│  │  "Describe your dream vacation"   │  │
│  │                                   │  │
│  │  🎁 +50 XP  🪙 +10 Coins         │  │
│  │                           Start → │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Recent Conversations          See All >│
│  ─────────────────────────────────────  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 💼 Job Interview Practice         │  │
│  │ Yesterday • Score: 82%            │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ ☕ Ordering at a Café             │  │
│  │ 2 days ago • Score: 88%           │  │
│  └───────────────────────────────────┘  │
│                                         │
├─────────────────────────────────────────┤
│  🏠      📚      📊      🏆      👤    │
│  Home   Topics  Progress Achieve Profile│
└─────────────────────────────────────────┘
```

### 3.5 Topics Screen

```
┌─────────────────────────────────────────┐
│                                         │
│  Choose a Topic                         │
│  What would you like to practice?       │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 🔍 Search topics...               │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Popular                                │
│  ─────────────────────────────────────  │
│                                         │
│  ┌─────────────────┐ ┌─────────────────┐│
│  │                 │ │                 ││
│  │      💼         │ │      ✈️         ││
│  │                 │ │                 ││
│  │   Business      │ │    Travel       ││
│  │                 │ │                 ││
│  │  12 scenarios   │ │  8 scenarios    ││
│  │                 │ │                 ││
│  └─────────────────┘ └─────────────────┘│
│                                         │
│  ┌─────────────────┐ ┌─────────────────┐│
│  │                 │ │                 ││
│  │      🎓         │ │      🍽️         ││
│  │                 │ │                 ││
│  │   Academic      │ │  Food & Dining  ││
│  │                 │ │                 ││
│  │  10 scenarios   │ │  6 scenarios    ││
│  │                 │ │                 ││
│  └─────────────────┘ └─────────────────┘│
│                                         │
│  Daily Life                             │
│  ─────────────────────────────────────  │
│                                         │
│  ┌─────────────────┐ ┌─────────────────┐│
│  │      🏠         │ │      🛒         ││
│  │   Family &      │ │    Shopping     ││
│  │   Home          │ │                 ││
│  └─────────────────┘ └─────────────────┘│
│                                         │
├─────────────────────────────────────────┤
│  🏠      📚      📊      🏆      👤    │
└─────────────────────────────────────────┘

Card Design:
- White background
- Subtle shadow
- 12px border radius
- Icon: 32px, centered
- Title: 16px semibold
- Subtitle: 12px, secondary color
```

### 3.6 Scenario Selection Screen

```
┌─────────────────────────────────────────┐
│  ←  Business English                    │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │  [Topic Illustration]             │  │
│  │  Professional setting             │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Practice professional English for      │
│  workplace success.                     │
│                                         │
│  Choose a Scenario                      │
│  ─────────────────────────────────────  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  🎯 Job Interview                 │  │
│  │                                   │  │
│  │  Practice answering common        │  │
│  │  interview questions              │  │
│  │                                   │  │
│  │  ⭐ Intermediate    ⏱️ 10-15 min  │  │
│  │                                   │  │
│  │  ┌─────────────────────────────┐  │  │
│  │  │        Start Practice       │  │  │
│  │  └─────────────────────────────┘  │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  📊 Giving a Presentation         │  │
│  │                                   │  │
│  │  Practice presenting your ideas   │  │
│  │  clearly and confidently          │  │
│  │                                   │  │
│  │  ⭐⭐ Upper-Int   ⏱️ 15-20 min    │  │
│  │                          Start →  │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  🤝 Meeting a Client         🔒   │  │
│  │                                   │  │
│  │  ⭐⭐⭐ Advanced    Premium only   │  │
│  └───────────────────────────────────┘  │
│                                         │
└─────────────────────────────────────────┘

Locked scenario: Gray overlay, lock icon
Difficulty stars: Filled vs outline
```

### 3.7 Conversation Screen (THE CORE)

```
┌─────────────────────────────────────────┐
│  ✕                    Job Interview     │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │         ┌─────────┐               │  │
│  │         │  🤖👩‍💼  │ AI Coach      │  │
│  │         └─────────┘               │  │
│  │                                   │  │
│  │  ┌──────────────────────────┐     │  │
│  │  │ Hello! I'm Sarah, your   │     │  │
│  │  │ interview coach. Let's   │     │  │
│  │  │ start with a common      │     │  │
│  │  │ question: Tell me about  │     │  │
│  │  │ yourself.                │     │  │
│  │  └──────────────────────────┘     │  │
│  │                          🔊 1:23  │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │     ┌──────────────────────────┐  │  │
│  │     │ I have been working in   │  │  │
│  │     │ software development for │  │  │
│  │     │ five years. I think I'm  │  │  │
│  │     │ good at problem solving. │  │  │
│  │     └──────────────────────────┘  │  │
│  │                                   │  │
│  │  ┌─────────────────────────────┐  │  │
│  │  │ 💬 Feedback                 │  │  │
│  │  │                             │  │  │
│  │  │ Pronunciation  ████████░ 85 │  │  │
│  │  │ Grammar        █████████ 92 │  │  │
│  │  │                             │  │  │
│  │  │ 💡 Try: "I have been" →     │  │  │
│  │  │    "I've been" (natural)    │  │  │
│  │  └─────────────────────────────┘  │  │
│  └───────────────────────────────────┘  │
│                                         │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │        ┌───────────────┐          │  │
│  │        │               │          │  │
│  │        │      🎤       │          │  │
│  │        │               │          │  │
│  │        │   Hold to     │          │  │
│  │        │    speak      │          │  │
│  │        │               │          │  │
│  │        └───────────────┘          │  │
│  │                                   │  │
│  │    (Tap and hold, then release)   │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
└─────────────────────────────────────────┘

WHILE RECORDING:
┌───────────────────────────────────────┐
│                                       │
│        ┌───────────────┐              │
│        │ ████████████  │              │
│        │  (waveform)   │              │
│        │               │              │
│        │      🛑       │              │
│        │               │              │
│        │   Recording   │              │
│        │    0:05       │              │
│        └───────────────┘              │
│                                       │
│   Release to send • Slide to cancel   │
│                                       │
└───────────────────────────────────────┘

Button states:
- Idle: Primary color, mic icon
- Recording: Red color, pulsing, stop icon
- Processing: Gray, spinner

AI Message bubble:
- Left aligned
- Light gray background (#F1F5F9)
- Avatar on top-left
- Audio playback button

User Message bubble:
- Right aligned
- Primary color background
- White text

Feedback Card:
- Collapsible (tap to expand)
- Skill bars with colors
- Suggestion in light blue tint
```

### 3.8 Conversation Screen - Recording State

```
┌─────────────────────────────────────────┐
│  ✕                    Job Interview     │
│                                         │
│                                         │
│       (conversation messages above)     │
│                                         │
│                                         │
│                                         │
│                                         │
├─────────────────────────────────────────┤
│                                         │
│                                         │
│    ┌─────────────────────────────────┐  │
│    │                                 │  │
│    │     I think my experience...   │  │
│    │     (live transcription)       │  │
│    │                                 │  │
│    └─────────────────────────────────┘  │
│                                         │
│                                         │
│         ╭───────────────────╮           │
│         │                   │           │
│         │   ▁▃▅▇█▇▅▃▁▃▅▇   │           │
│         │    (waveform)     │           │
│         │                   │           │
│         │       ⬛          │           │
│         │                   │           │
│         │     0:08          │           │
│         │                   │           │
│         ╰───────────────────╯           │
│              (red pulsing)              │
│                                         │
│      Listening... Release to send       │
│                                         │
└─────────────────────────────────────────┘

Visual Details:
- Live transcription appears above mic
- Waveform animates with voice
- Button pulses red gently
- Timer counts up
- Instruction text at bottom
```

### 3.9 Conversation Summary Screen

```
┌─────────────────────────────────────────┐
│  ✕                      Session Summary │
│                                         │
│         ┌─────────────────────┐         │
│         │                     │         │
│         │        84           │         │
│         │                     │         │
│         │   Overall Score     │         │
│         │                     │         │
│         │   ⭐ IELTS ~6.5     │         │
│         │                     │         │
│         └─────────────────────┘         │
│           (gradient primary)            │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │  Pronunciation   ████████░░  85%  │  │
│  │  ●───────────────●────────────○   │  │
│  │                                   │  │
│  │  Grammar         █████████░  92%  │  │
│  │  ●───────────────●────────────●   │  │
│  │                                   │  │
│  │  Vocabulary      ███████░░░  78%  │  │
│  │  ●───────────────●────────○───○   │  │
│  │                                   │  │
│  │  Fluency         ████████░░  82%  │  │
│  │  ●───────────────●────────────○   │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Session Stats                          │
│  ─────────────────────────────────────  │
│  │ 🗣️ 12 turns     │ 📝 245 words    │  │
│  │ ⏱️ 8 minutes    │ 🎯 +65 XP       │  │
│                                         │
│  Feedback                               │
│  ─────────────────────────────────────  │
│  ┌───────────────────────────────────┐  │
│  │ ✨ Strengths                      │  │
│  │                                   │  │
│  │ • Good use of professional       │  │
│  │   vocabulary                     │  │
│  │ • Clear sentence structure        │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 📈 Areas to Improve               │  │
│  │                                   │  │
│  │ • Practice "th" sound (think)    │  │
│  │ • Reduce filler words (um, uh)   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │          Practice Again           │  │
│  └───────────────────────────────────┘  │
│                                         │
│           Back to Home                  │
│                                         │
└─────────────────────────────────────────┘

Visual Details:
- Big score in gradient card
- IELTS estimate as badge
- Skill bars with skill-specific colors
- Stats in 2x2 grid
- Strengths: green left border
- Improve: amber left border
```

### 3.10 Progress Screen

```
┌─────────────────────────────────────────┐
│                                         │
│  Your Progress                          │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │     Level: B1 Intermediate        │  │
│  │                                   │  │
│  │     ████████████████░░░░░  78%    │  │
│  │                                   │  │
│  │     4,250 XP to B2                │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  This Week                              │
│  ─────────────────────────────────────  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │   M   T   W   T   F   S   S       │  │
│  │   █   █   █   █   ░   ░   ░       │  │
│  │   ▓   █   █   ▓   ░   ░   ░       │  │
│  │   ▓   █   ▓   ▓   ░   ░   ░       │  │
│  │   10  15  12  8   -   -   -       │  │
│  │                                   │  │
│  │   Total: 45 min  |  Streak: 4 🔥  │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Skills                                 │
│  ─────────────────────────────────────  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 🎤 Pronunciation              85  │  │
│  │ ●━━━━━━━━━━━━━━━━━━━━━━━━━━○━━○ > │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 📝 Grammar                    92  │  │
│  │ ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━○━○ > │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 📚 Vocabulary                 78  │  │
│  │ ●━━━━━━━━━━━━━━━━━━━━━━━━○━━━━━━○ > │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │ 💨 Fluency                    82  │  │
│  │ ●━━━━━━━━━━━━━━━━━━━━━━━━━━○━━━━○ > │  │
│  └───────────────────────────────────┘  │
│                                         │
├─────────────────────────────────────────┤
│  🏠      📚      📊      🏆      👤    │
└─────────────────────────────────────────┘

Visual Details:
- Activity chart: Bar chart with gradient
- Skill cards: Tappable for details
- Each skill has its own color
- Arrow indicates tappable
- Score shown prominently
```

### 3.11 Achievements Screen

```
┌─────────────────────────────────────────┐
│                                         │
│  Achievements                           │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │  🏆  12 / 48 Unlocked             │  │
│  │                                   │  │
│  │  ████████░░░░░░░░░░░░░░  25%      │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Recent                                 │
│  ─────────────────────────────────────  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  ┌─────┐                          │  │
│  │  │ 🌟  │  First Steps             │  │
│  │  │     │  Complete your first     │  │
│  │  └─────┘  conversation            │  │
│  │                                   │  │
│  │           CLAIMED  +50 XP         │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  ┌─────┐                          │  │
│  │  │ 🔥  │  On Fire!                │  │
│  │  │     │  Maintain a 7-day        │  │
│  │  └─────┘  streak                  │  │
│  │                                   │  │
│  │           5/7 days                │  │
│  │  ████████████████░░░░░░░  71%     │  │
│  └───────────────────────────────────┘  │
│                                         │
│  Milestones                             │
│  ─────────────────────────────────────  │
│                                         │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │   🎯    │ │   📚    │ │   🎤    │   │
│  │   10    │ │   100   │ │   90+   │   │
│  │ convos  │ │  words  │ │  score  │   │
│  │ ✓ Done  │ │  45/100 │ │   🔒    │   │
│  └─────────┘ └─────────┘ └─────────┘   │
│                                         │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │   💎    │ │   👑    │ │   ⭐    │   │
│  │  RARE   │ │  EPIC   │ │ LEGEND  │   │
│  │   🔒    │ │   🔒    │ │   🔒    │   │
│  └─────────┘ └─────────┘ └─────────┘   │
│                                         │
├─────────────────────────────────────────┤
│  🏠      📚      📊      🏆      👤    │
└─────────────────────────────────────────┘

Badge States:
- Unlocked: Full color, glow effect
- In Progress: Color + progress bar
- Locked: Grayscale, lock icon
- Rare badges: Special border (purple/gold)
```

### 3.12 Profile Screen

```
┌─────────────────────────────────────────┐
│                                    ⚙️   │
│                                         │
│            ┌───────────┐                │
│            │           │                │
│            │    👤     │                │
│            │           │                │
│            └───────────┘                │
│            (avatar 80px)                │
│                                         │
│            Prajwal Raj                  │
│            @prajwal                     │
│                                         │
│            ┌─────────────────┐          │
│            │   Edit Profile  │          │
│            └─────────────────┘          │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │  🔥 7 Day    🎯 Level    🏆 12   │  │
│  │    Streak      B1      Badges    │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  Learning                         │  │
│  │  ─────────────────────────────────│  │
│  │                                   │  │
│  │  🌐 Native Language      Hindi   >│  │
│  │  🎯 Target Level         B2      >│  │
│  │  ⏱️ Daily Goal           10 min  >│  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  Subscription                     │  │
│  │  ─────────────────────────────────│  │
│  │                                   │  │
│  │  Free Plan                        │  │
│  │  3 conversations/day              │  │
│  │                                   │  │
│  │  ┌─────────────────────────────┐  │  │
│  │  │     Upgrade to Pro 👑       │  │  │
│  │  └─────────────────────────────┘  │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ┌───────────────────────────────────┐  │
│  │  📊 View Full Stats              >│  │
│  │  📜 Conversation History         >│  │
│  │  🏆 Leaderboard                  >│  │
│  └───────────────────────────────────┘  │
│                                         │
├─────────────────────────────────────────┤
│  🏠      📚      📊      🏆      👤    │
└─────────────────────────────────────────┘
```

---

## 4. Component Library

### 4.1 Buttons

```
PRIMARY BUTTON
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│              Start Practice             │
└─────────────────────────────────────────┘
- Background: #6366F1
- Text: White, 16px, Semibold
- Height: 52px
- Border Radius: 12px
- Shadow: Small

SECONDARY BUTTON
─────────────────────────────────────────
┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
│              Learn More                 │
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
- Background: Transparent
- Border: 1px #6366F1
- Text: #6366F1, 16px, Semibold
- Height: 52px
- Border Radius: 12px

TEXT BUTTON
─────────────────────────────────────────
         Skip for now

- Background: Transparent
- Text: #64748B, 14px, Medium
- No border

ICON BUTTON
─────────────────────────────────────────
  ╭─────╮
  │  ⚙️  │
  ╰─────╯

- Size: 44x44px (tap target)
- Icon: 24px
- Border Radius: Full

LOADING BUTTON
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│              ◌ Loading...               │
└─────────────────────────────────────────┘
- Same as primary but disabled
- Spinner + text
```

### 4.2 Input Fields

```
TEXT INPUT (Default)
─────────────────────────────────────────
  EMAIL ADDRESS

  ┌───────────────────────────────────────┐
  │ ✉️   Enter your email                 │
  └───────────────────────────────────────┘

- Label: 12px, Medium, #1E293B
- Gap: 8px
- Border: 1px #E2E8F0
- Background: White
- Placeholder: #94A3B8
- Padding: 16px
- Height: 56px
- Border Radius: 12px


TEXT INPUT (Focused)
─────────────────────────────────────────
  EMAIL ADDRESS

  ┌───────────────────────────────────────┐
  │ ✉️   john@example.com                 │
  └───────────────────────────────────────┘
              (Primary border 2px)

- Border: 2px #6366F1


TEXT INPUT (Error)
─────────────────────────────────────────
  EMAIL ADDRESS

  ┌───────────────────────────────────────┐
  │ ✉️   invalid-email                    │
  └───────────────────────────────────────┘
              (Red border)
  ⚠️ Please enter a valid email

- Border: 1px #EF4444
- Error text: 12px, #EF4444


PASSWORD INPUT
─────────────────────────────────────────
  PASSWORD

  ┌───────────────────────────────────────┐
  │ 🔒   ••••••••                     👁️  │
  └───────────────────────────────────────┘

- Toggle visibility icon on right
```

### 4.3 Cards

```
STANDARD CARD
─────────────────────────────────────────
┌───────────────────────────────────────┐
│                                       │
│   Card Title                          │
│                                       │
│   Card content goes here. This is     │
│   a standard card with padding.       │
│                                       │
└───────────────────────────────────────┘

- Background: White
- Border: 1px #E2E8F0
- Border Radius: 12px
- Padding: 16px
- Shadow: Small


TOPIC CARD
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│                                         │
│              💼                         │
│                                         │
│           Business                      │
│                                         │
│        12 scenarios                     │
│                                         │
└─────────────────────────────────────────┘

- Icon: 32px, centered
- Title: 16px, Semibold
- Subtitle: 12px, #64748B


GRADIENT CARD (Streak, Score)
─────────────────────────────────────────
╔═════════════════════════════════════════╗
║                                         ║
║   🔥  7                                 ║
║                                         ║
║   Day Streak                            ║
║                                         ║
╚═════════════════════════════════════════╝

- Gradient: Linear (e.g., #F59E0B → #F97316)
- Text: White
- Border Radius: 12px
```

### 4.4 Chat Bubbles

```
AI MESSAGE
─────────────────────────────────────────
  ┌───────┐
  │ 🤖    │
  └───────┘
  ┌──────────────────────────────────┐
  │ Hello! I'm Sarah, your English   │
  │ coach. How can I help you        │
  │ practice today?                  │
  └──────────────────────────────────┘
                              🔊 0:08

- Avatar: 32px circle, top-left
- Bubble: #F1F5F9 background
- Text: #1E293B, 14px
- Border Radius: 16px 16px 16px 4px
- Max Width: 80%
- Play button: Secondary text color


USER MESSAGE
─────────────────────────────────────────
               ┌──────────────────────────────────┐
               │ I want to practice for my job    │
               │ interview tomorrow.              │
               └──────────────────────────────────┘

- Bubble: #6366F1 background
- Text: White, 14px
- Border Radius: 16px 16px 4px 16px
- Aligned right


FEEDBACK BUBBLE (Expandable)
─────────────────────────────────────────
  ┌───────────────────────────────────────┐
  │ 💬 Feedback                      ▼    │
  ├───────────────────────────────────────┤
  │                                       │
  │  Pronunciation   ████████░░  85%      │
  │  Grammar         █████████░  92%      │
  │                                       │
  │  💡 Tip: "I have been" sounds more    │
  │     natural as "I've been"            │
  │                                       │
  └───────────────────────────────────────┘

- Background: #F0F9FF (light blue tint)
- Border: 1px #BAE6FD
- Collapsible header
```

### 4.5 Progress Indicators

```
LINEAR PROGRESS
─────────────────────────────────────────
  ████████████████░░░░░░░░░░  65%

- Height: 8px
- Background: #E2E8F0
- Fill: Gradient or solid color
- Border Radius: 4px


CIRCULAR PROGRESS (Score)
─────────────────────────────────────────
      ╭───────────╮
    ╭─│           │─╮
   │  │           │  │
   │  │    85     │  │
   │  │           │  │
    ╰─│           │─╰
      ╰───────────╯

- Stroke Width: 8px
- Size: 80-120px
- Background Track: #E2E8F0
- Progress: Skill-specific color


SKILL BAR
─────────────────────────────────────────
  Pronunciation                    85

  ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━○━━○

- Height: 8px
- Dots mark levels (60, 80, 100)
- Color: Skill-specific (#8B5CF6 for pronunciation)
```

### 4.6 Navigation

```
BOTTOM NAVIGATION BAR
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│                                         │
│  🏠       📚       📊       🏆       👤 │
│  Home   Topics  Progress Achieve Profile│
│                                         │
│   ●                                     │
│ (active indicator)                      │
│                                         │
└─────────────────────────────────────────┘

- Height: 64px + safe area
- Background: White
- Shadow: Medium (upward)
- Active: Primary color + indicator dot
- Inactive: #64748B


APP BAR
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│  ←    Page Title                   ⚙️   │
└─────────────────────────────────────────┘

- Height: 56px
- Background: Transparent or White
- Back button: 24px icon
- Title: 18px, Semibold, centered or left
- Actions: Right aligned
```

---

## 5. Micro-Interactions & Animations

### 5.1 Button Interactions

```
BUTTON PRESS
─────────────────────────────────────────
Idle:       ┌─────────────────┐
            │    Start        │  (normal)
            └─────────────────┘

Pressed:    ┌─────────────────┐
            │    Start        │  (scale: 0.98)
            └─────────────────┘     (darker shade)

Released:   ┌─────────────────┐
            │    Start        │  (spring back)
            └─────────────────┘

Duration: 100ms
Easing: ease-out
```

### 5.2 Voice Button Animation

```
IDLE STATE
─────────────────────────────────────────
         ╭───────────────╮
         │               │
         │      🎤       │
         │               │
         ╰───────────────╯
         (primary color)


RECORDING STATE
─────────────────────────────────────────

      ╭ ─ ─ ─ ─ ─ ─ ─ ─ ─ ╮   (pulse ring 1)
     ╭ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ╮  (pulse ring 2)
    ╭───────────────────────╮
    │                       │
    │    ▁▃▅▇█▇▅▃▁         │  (waveform)
    │         ⬛            │  (stop icon)
    │       0:05           │
    ╰───────────────────────╯
     ╰ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ╯
      ╰ ─ ─ ─ ─ ─ ─ ─ ─ ─ ╯

         (red color)
         (2 pulsing rings, staggered)

Animation:
- Scale up: 64px → 80px (200ms)
- Color: Primary → Red (200ms)
- Pulse rings: Fade out + scale up (1s loop)
- Waveform: Follows audio amplitude (real-time)


PROCESSING STATE
─────────────────────────────────────────
         ╭───────────────╮
         │               │
         │      ◌        │  (spinner)
         │               │
         ╰───────────────╯
         (gray color)
```

### 5.3 Feedback Reveal

```
STEP 1: Message sent
─────────────────────────────────────────
               ┌──────────────────────┐
               │ User message here... │
               └──────────────────────┘

STEP 2: Feedback slides up (300ms)
─────────────────────────────────────────
               ┌──────────────────────┐
               │ User message here... │
               └──────────────────────┘
                    ↑ (slide up)
               ┌──────────────────────┐
               │ 💬 Feedback    ▼     │
               │  Pron: ████ 85%      │
               └──────────────────────┘

Animation:
- Delay: 500ms after message
- Slide from bottom: translateY(20px) → 0
- Fade in: opacity 0 → 1
- Duration: 300ms
- Easing: ease-out
```

### 5.4 Score Celebration

```
WHEN SCORE > 90:
─────────────────────────────────────────

                ✨  ✨
              ✨      ✨
            ✨    92    ✨
              ✨      ✨
                ✨  ✨

           Excellent! 🎉

Animation:
- Score counter: 0 → 92 (1.5s)
- Sparkles: Random positions, fade in/out
- Scale bounce: 1 → 1.1 → 1 (spring)
- Confetti particles (optional)
```

### 5.5 Streak Fire Animation

```
STREAK WIDGET
─────────────────────────────────────────
         🔥
         ↑↑
        (flames flicker)

         7

Animation:
- Fire emoji: Slight scale pulse (0.95 → 1.05)
- Glow effect behind
- On increment: Burst animation
```

### 5.6 Achievement Unlock

```
ACHIEVEMENT POPUP
─────────────────────────────────────────

    ┌─────────────────────────────────┐
    │                                 │
    │     ✨ Achievement Unlocked ✨   │
    │                                 │
    │          ┌─────────┐            │
    │          │   🌟    │            │
    │          │         │            │
    │          └─────────┘            │
    │                                 │
    │        First Steps              │
    │                                 │
    │    Complete your first          │
    │    conversation                 │
    │                                 │
    │         +50 XP ✓                │
    │                                 │
    │    ┌─────────────────────────┐  │
    │    │        Claim            │  │
    │    └─────────────────────────┘  │
    │                                 │
    └─────────────────────────────────┘

Animation:
- Slide up from bottom
- Badge: Scale 0 → 1.2 → 1 (bounce)
- Sparkles around badge
- Haptic feedback on mobile
```

### 5.7 Page Transitions

```
PUSH NAVIGATION (Screen A → Screen B)
─────────────────────────────────────────
Screen A slides left + fades out
Screen B slides in from right

Duration: 300ms
Easing: ease-in-out


BOTTOM SHEET
─────────────────────────────────────────
Slides up from bottom
Background dims (opacity 0 → 0.5)

Duration: 250ms
Easing: ease-out


TAB SWITCH (Bottom nav)
─────────────────────────────────────────
Fade transition
No slide (feels snappy)

Duration: 150ms
```

---

## 6. User Flows

### 6.1 First-Time User Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           FIRST TIME USER FLOW                                   │
└─────────────────────────────────────────────────────────────────────────────────┘

  ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
  │         │     │         │     │         │     │         │     │         │
  │ Splash  │────►│Onboard 1│────►│Onboard 2│────►│Onboard 3│────►│ Sign Up │
  │         │     │         │     │         │     │         │     │         │
  └─────────┘     └─────────┘     └─────────┘     └─────────┘     └────┬────┘
                                                                       │
                                                                       ▼
  ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
  │         │     │         │     │         │     │         │     │         │
  │  Home   │◄────│ Set     │◄────│ Choose  │◄────│  Level  │◄────│ Verify  │
  │         │     │ Goals   │     │ Topics  │     │  Test   │     │  Email  │
  └─────────┘     └─────────┘     └─────────┘     └─────────┘     └─────────┘
                       │
                       │ (optional)
                       ▼
                  ┌─────────┐
                  │ Enable  │
                  │ Notif.  │
                  └─────────┘
```

### 6.2 Conversation Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           CONVERSATION USER FLOW                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

  ┌─────────┐     ┌─────────┐     ┌─────────┐     ┌─────────┐
  │         │     │         │     │         │     │         │
  │  Home   │────►│ Topics  │────►│Scenarios│────►│  Convo  │
  │         │     │         │     │         │     │ Screen  │
  └─────────┘     └─────────┘     └─────────┘     └────┬────┘
       │                                               │
       │                                               ▼
       │                                    ┌───────────────────┐
       │                                    │                   │
       │         ┌──────────────────────────│  CONVERSATION    │
       │         │                          │      LOOP         │
       │         │                          │                   │
       │         │    ┌─────────┐           │  1. AI speaks     │
       │         │    │  Exit?  │◄──────────│  2. User listens  │
       │         │    │  (Yes)  │           │  3. User speaks   │
       │         │    └────┬────┘           │  4. Get feedback  │
       │         │         │                │  5. Repeat...     │
       │         │         ▼                │                   │
       │         │    ┌─────────┐           └─────────┬─────────┘
       │         │    │         │                     │
       │         └────│ Summary │◄────────────────────┘
       │              │         │         (End conversation)
       │              └────┬────┘
       │                   │
       │                   ▼
       │              ┌─────────┐
       └──────────────│  Home   │
                      │ (XP +)  │
                      └─────────┘
```

### 6.3 Daily Engagement Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           DAILY ENGAGEMENT LOOP                                  │
└─────────────────────────────────────────────────────────────────────────────────┘

         ┌─────────────────────────────────────────────────────────┐
         │                                                         │
         │                    ┌─────────────┐                      │
         │                    │             │                      │
         │                    │ Push Notif  │ ◄──── 9 AM reminder  │
         │                    │ "Continue   │                      │
         │                    │  streak!"   │                      │
         │                    │             │                      │
         │                    └──────┬──────┘                      │
         │                           │                             │
         │                           ▼                             │
         │                    ┌─────────────┐                      │
         │                    │             │                      │
         │                    │  Open App   │                      │
         │                    │             │                      │
         │                    └──────┬──────┘                      │
         │                           │                             │
         │                           ▼                             │
         │           ┌─────────────────────────────┐               │
         │           │                             │               │
         │           │   See streak, daily goal   │               │
         │           │   See daily challenge      │               │
         │           │                             │               │
         │           └──────────────┬──────────────┘               │
         │                          │                              │
         │            ┌─────────────┼─────────────┐                │
         │            │             │             │                │
         │            ▼             ▼             ▼                │
         │     ┌───────────┐ ┌───────────┐ ┌───────────┐          │
         │     │           │ │           │ │           │          │
         │     │ Free Talk │ │ Scenario  │ │ Challenge │          │
         │     │           │ │           │ │           │          │
         │     └─────┬─────┘ └─────┬─────┘ └─────┬─────┘          │
         │           │             │             │                 │
         │           └─────────────┼─────────────┘                 │
         │                         │                               │
         │                         ▼                               │
         │                  ┌─────────────┐                        │
         │                  │             │                        │
         │                  │  Complete   │                        │
         │                  │  Session    │                        │
         │                  │             │                        │
         │                  └──────┬──────┘                        │
         │                         │                               │
         │                         ▼                               │
         │     ┌───────────────────────────────────────┐           │
         │     │                                       │           │
         │     │  ✓ Streak maintained                 │           │
         │     │  ✓ XP earned                         │           │
         │     │  ✓ Progress updated                  │           │
         │     │  ✓ Achievement check                 │           │
         │     │                                       │           │
         │     └───────────────────────────────────────┘           │
         │                         │                               │
         └─────────────────────────┼───────────────────────────────┘
                                   │
                                   ▼
                            (Next day...)
```

---

## 7. Accessibility

### 7.1 Color Contrast

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           COLOR CONTRAST RATIOS                                  │
└─────────────────────────────────────────────────────────────────────────────────┘

All text must meet WCAG AA standards (4.5:1 for normal, 3:1 for large)

✓ Primary Text (#1E293B) on White: 12.5:1
✓ Secondary Text (#64748B) on White: 4.6:1
✓ White on Primary (#6366F1): 4.8:1
✓ White on Error (#EF4444): 4.5:1
```

### 7.2 Touch Targets

```
MINIMUM TAP TARGET: 44x44px

✓ Buttons: 52px height
✓ Icons: 44px tap area (even if icon is 24px)
✓ List items: 56px minimum height
✓ Input fields: 56px height
```

### 7.3 Screen Reader Support

```
All interactive elements must have:
- Accessible labels
- Role descriptions
- State announcements

Example:
┌─────────────────────────────────────────┐
│      🎤  Start Recording                │
└─────────────────────────────────────────┘

Label: "Start recording button"
Hint: "Double tap to start recording your voice"
State: "Recording" / "Not recording"
```

### 7.4 Motion Preferences

```
Respect "Reduce Motion" system setting:
- Replace animations with fades
- Reduce parallax effects
- Keep essential feedback animations

@media (prefers-reduced-motion: reduce) {
  // Simplified animations
}
```

---

## 8. Dark Mode

### 8.1 Dark Color Palette

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              DARK MODE COLORS                                    │
└─────────────────────────────────────────────────────────────────────────────────┘

BACKGROUNDS
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │
│ Background │  │  Surface   │  │  Elevated  │
│  #0F172A   │  │  #1E293B   │  │  #334155   │
│            │  │            │  │            │
│ Slate-900  │  │ Slate-800  │  │ Slate-700  │
└────────────┘  └────────────┘  └────────────┘

TEXT
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐  ┌────────────┐  ┌────────────┐
│            │  │            │  │            │
│  Primary   │  │ Secondary  │  │  Tertiary  │
│  #F1F5F9   │  │  #94A3B8   │  │  #64748B   │
│            │  │            │  │            │
│ Slate-100  │  │ Slate-400  │  │ Slate-500  │
└────────────┘  └────────────┘  └────────────┘

BORDERS
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐
│            │
│   Border   │
│  #334155   │
│            │
│ Slate-700  │
└────────────┘

PRIMARY (same, slightly brighter for contrast)
──────────────────────────────────────────────────────────────────────────────────
┌────────────┐
│            │
│  Primary   │
│  #818CF8   │  (lighter than light mode)
│            │
│ Indigo-400 │
└────────────┘
```

### 8.2 Dark Mode Screens

```
HOME SCREEN (DARK)
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│                          #0F172A        │
│  Good Evening 👋                        │
│  Prajwal               #F1F5F9 text     │
│                                         │
│  ┌─────────────────┐ ┌─────────────────┐│
│  │ #1E293B         │ │  #1E293B        ││
│  │ 🔥              │ │                 ││
│  │                 │ │  Today's Goal   ││
│  │      7          │ │  ████████░░     ││
│  │                 │ │                 ││
│  │  Day Streak     │ │  ✓ Keep going!  ││
│  │  (gradient)     │ │                 ││
│  └─────────────────┘ └─────────────────┘│
│                                         │
│  #334155 border on cards                │
│                                         │
└─────────────────────────────────────────┘


CONVERSATION SCREEN (DARK)
─────────────────────────────────────────
┌─────────────────────────────────────────┐
│  ✕                    Job Interview     │
│                        #0F172A          │
│                                         │
│  ┌──────────────────────────┐           │
│  │ Hello! I'm Sarah...     │           │
│  └──────────────────────────┘           │
│     #1E293B (AI bubble)                 │
│                                         │
│               ┌──────────────────────┐  │
│               │ I have been working  │  │
│               │ in software...       │  │
│               └──────────────────────┘  │
│                    #818CF8 (User bubble)│
│                                         │
│        ╭───────────────╮                │
│        │      🎤       │                │
│        │               │                │
│        ╰───────────────╯                │
│          #818CF8                        │
│                                         │
└─────────────────────────────────────────┘
```

### 8.3 Auto Dark Mode

```
System preference detection:

┌─────────────────────────────────────────┐
│  Theme Settings                         │
│  ─────────────────────────────────────  │
│                                         │
│  ○ Light                                │
│  ○ Dark                                 │
│  ● System (Auto)  ← Default             │
│                                         │
└─────────────────────────────────────────┘

Flutter implementation:
- ThemeMode.system as default
- Smooth transition (200ms)
- Persist user preference
```

---

## Summary

This UI/UX document defines:

1. **Design Philosophy** - Encouraging, minimal, accessible
2. **Visual Identity** - Colors, typography, spacing, shadows
3. **15+ Screen Designs** - Detailed wireframes with specs
4. **Component Library** - Buttons, inputs, cards, navigation
5. **Micro-Interactions** - Animations for key interactions
6. **User Flows** - First-time, conversation, daily engagement
7. **Accessibility** - Contrast, touch targets, screen readers
8. **Dark Mode** - Complete dark palette and examples

The design prioritizes:
- **Low cognitive load** - Users focus on speaking, not UI
- **Immediate feedback** - Every action has visual response
- **Celebration** - Progress and achievements are highlighted
- **Confidence building** - Supportive, non-judgmental feel
