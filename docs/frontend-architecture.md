# Flutter Frontend Architecture - Complete Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026
> **Framework**: Flutter 3.x with Dart 3.x

---

## Table of Contents

1. [Libraries & Dependencies](#1-libraries--dependencies)
2. [Project Folder Structure](#2-project-folder-structure)
3. [File Purposes & Responsibilities](#3-file-purposes--responsibilities)
4. [State Management Architecture](#4-state-management-architecture)
5. [Screen & Navigation Structure](#5-screen--navigation-structure)
6. [Theming & Design System](#6-theming--design-system)
7. [Testing Strategy](#7-testing-strategy)
8. [Best Practices](#8-best-practices)

**Related Documents:**
- `frontend-services.md` - API, WebSocket, Audio services
- `frontend-screens.md` - All screens and widgets

---

## 1. Libraries & Dependencies

### 1.1 Core Framework

| Package | Version | Purpose |
|---------|---------|---------|
| `flutter` | 3.22.x | UI framework |
| `flutter_localizations` | SDK | Internationalization |

### 1.2 State Management

| Package | Version | Purpose |
|---------|---------|---------|
| `flutter_riverpod` | ^2.5.x | State management |
| `riverpod_annotation` | ^2.3.x | Code generation for Riverpod |
| `riverpod_generator` | ^2.4.x | Provider code generation |

### 1.3 Navigation

| Package | Version | Purpose |
|---------|---------|---------|
| `go_router` | ^14.x | Declarative routing |
| `flutter_native_splash` | ^2.4.x | Native splash screen |

### 1.4 Networking

| Package | Version | Purpose |
|---------|---------|---------|
| `dio` | ^5.4.x | HTTP client |
| `retrofit` | ^4.1.x | Type-safe API client |
| `retrofit_generator` | ^8.1.x | Retrofit code generation |
| `web_socket_channel` | ^2.4.x | WebSocket connections |
| `connectivity_plus` | ^6.0.x | Network connectivity |

### 1.5 Audio Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `flutter_sound` | ^9.2.x | Audio recording/playback |
| `audio_session` | ^0.1.x | Audio session management |
| `just_audio` | ^0.9.x | Advanced audio playback |
| `permission_handler` | ^11.3.x | Microphone permissions |
| `opus_flutter` | ^3.0.x | Opus codec for compression |

### 1.6 Local Storage

| Package | Version | Purpose |
|---------|---------|---------|
| `hive` | ^2.2.x | NoSQL local database |
| `hive_flutter` | ^1.1.x | Hive Flutter bindings |
| `flutter_secure_storage` | ^9.0.x | Secure credential storage |
| `shared_preferences` | ^2.2.x | Simple key-value storage |

### 1.7 Authentication

| Package | Version | Purpose |
|---------|---------|---------|
| `google_sign_in` | ^6.2.x | Google OAuth |
| `sign_in_with_apple` | ^6.1.x | Apple OAuth |
| `firebase_auth` | ^4.19.x | Firebase authentication |
| `firebase_core` | ^2.31.x | Firebase core |

### 1.8 UI Components

| Package | Version | Purpose |
|---------|---------|---------|
| `flutter_svg` | ^2.0.x | SVG rendering |
| `cached_network_image` | ^3.3.x | Image caching |
| `shimmer` | ^3.0.x | Loading shimmer effects |
| `lottie` | ^3.1.x | Lottie animations |
| `flutter_animate` | ^4.5.x | Animation utilities |
| `fl_chart` | ^0.68.x | Charts and graphs |
| `percent_indicator` | ^4.2.x | Progress indicators |

### 1.9 Forms & Validation

| Package | Version | Purpose |
|---------|---------|---------|
| `reactive_forms` | ^17.0.x | Reactive form handling |
| `pinput` | ^4.0.x | OTP input fields |
| `intl_phone_field` | ^3.2.x | Phone number input |

### 1.10 Utilities

| Package | Version | Purpose |
|---------|---------|---------|
| `intl` | ^0.19.x | Internationalization |
| `timeago` | ^3.6.x | Relative time formatting |
| `url_launcher` | ^6.2.x | Open URLs |
| `share_plus` | ^9.0.x | Share content |
| `package_info_plus` | ^8.0.x | App version info |
| `device_info_plus` | ^10.1.x | Device information |
| `path_provider` | ^2.1.x | File system paths |
| `uuid` | ^4.4.x | UUID generation |

### 1.11 Push Notifications

| Package | Version | Purpose |
|---------|---------|---------|
| `firebase_messaging` | ^14.9.x | FCM push notifications |
| `flutter_local_notifications` | ^17.1.x | Local notifications |

### 1.12 Analytics & Monitoring

| Package | Version | Purpose |
|---------|---------|---------|
| `firebase_analytics` | ^10.10.x | Usage analytics |
| `firebase_crashlytics` | ^3.5.x | Crash reporting |
| `sentry_flutter` | ^8.2.x | Error tracking |

### 1.13 Payments

| Package | Version | Purpose |
|---------|---------|---------|
| `razorpay_flutter` | ^1.3.x | Razorpay integration |
| `flutter_stripe` | ^10.1.x | Stripe integration |

### 1.14 Development & Build

| Package | Version | Purpose |
|---------|---------|---------|
| `build_runner` | ^2.4.x | Code generation |
| `json_serializable` | ^6.8.x | JSON serialization |
| `freezed` | ^2.5.x | Immutable classes |
| `freezed_annotation` | ^2.4.x | Freezed annotations |
| `envied` | ^0.5.x | Environment variables |
| `envied_generator` | ^0.5.x | Env code generation |

### 1.15 Testing

| Package | Version | Purpose |
|---------|---------|---------|
| `flutter_test` | SDK | Widget testing |
| `mockito` | ^5.4.x | Mocking |
| `mocktail` | ^1.0.x | Simplified mocking |
| `network_image_mock` | ^2.1.x | Mock network images |
| `golden_toolkit` | ^0.15.x | Golden tests |
| `integration_test` | SDK | Integration testing |

### 1.16 Complete pubspec.yaml

```yaml
name: english_ai_app
description: AI-powered English communication practice app
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: '>=3.3.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  flutter_localizations:
    sdk: flutter

  # State Management
  flutter_riverpod: ^2.5.1
  riverpod_annotation: ^2.3.5

  # Navigation
  go_router: ^14.1.4
  flutter_native_splash: ^2.4.0

  # Networking
  dio: ^5.4.3
  retrofit: ^4.1.0
  web_socket_channel: ^2.4.5
  connectivity_plus: ^6.0.3

  # Audio
  flutter_sound: ^9.2.13
  audio_session: ^0.1.19
  just_audio: ^0.9.37
  permission_handler: ^11.3.1

  # Local Storage
  hive: ^2.2.3
  hive_flutter: ^1.1.0
  flutter_secure_storage: ^9.0.0
  shared_preferences: ^2.2.3

  # Authentication
  google_sign_in: ^6.2.1
  sign_in_with_apple: ^6.1.0
  firebase_auth: ^4.19.5
  firebase_core: ^2.31.0

  # UI Components
  flutter_svg: ^2.0.10+1
  cached_network_image: ^3.3.1
  shimmer: ^3.0.0
  lottie: ^3.1.0
  flutter_animate: ^4.5.0
  fl_chart: ^0.68.0
  percent_indicator: ^4.2.3

  # Forms
  reactive_forms: ^17.0.1
  pinput: ^4.0.0
  intl_phone_field: ^3.2.0

  # Utilities
  intl: ^0.19.0
  timeago: ^3.6.1
  url_launcher: ^6.2.6
  share_plus: ^9.0.0
  package_info_plus: ^8.0.0
  device_info_plus: ^10.1.0
  path_provider: ^2.1.3
  uuid: ^4.4.0

  # Push Notifications
  firebase_messaging: ^14.9.2
  flutter_local_notifications: ^17.1.2

  # Analytics
  firebase_analytics: ^10.10.5
  firebase_crashlytics: ^3.5.5
  sentry_flutter: ^8.2.0

  # Payments
  razorpay_flutter: ^1.3.6

  # Code Generation Runtime
  freezed_annotation: ^2.4.1
  json_annotation: ^4.9.0
  envied: ^0.5.4+1

dev_dependencies:
  flutter_test:
    sdk: flutter
  integration_test:
    sdk: flutter

  # Code Generation
  build_runner: ^2.4.9
  riverpod_generator: ^2.4.0
  retrofit_generator: ^8.1.0
  json_serializable: ^6.8.0
  freezed: ^2.5.2
  hive_generator: ^2.0.1
  envied_generator: ^0.5.4+1

  # Testing
  mockito: ^5.4.4
  mocktail: ^1.0.3
  network_image_mock: ^2.1.1
  golden_toolkit: ^0.15.0

  # Linting
  flutter_lints: ^3.0.2

flutter:
  uses-material-design: true

  assets:
    - assets/images/
    - assets/icons/
    - assets/animations/
    - assets/audio/

  fonts:
    - family: Inter
      fonts:
        - asset: assets/fonts/Inter-Regular.ttf
        - asset: assets/fonts/Inter-Medium.ttf
          weight: 500
        - asset: assets/fonts/Inter-SemiBold.ttf
          weight: 600
        - asset: assets/fonts/Inter-Bold.ttf
          weight: 700
```

---

## 2. Project Folder Structure

```
lib/
│
├── main.dart                           # App entry point
├── app.dart                            # MaterialApp configuration
├── bootstrap.dart                      # App initialization
│
├── core/                               # Core utilities & config
│   ├── config/                         # App configuration
│   │   ├── app_config.dart            # Environment config
│   │   ├── env/                       # Environment variables
│   │   │   ├── env.dart              # Envied config
│   │   │   └── env.g.dart            # Generated
│   │   └── firebase_options.dart      # Firebase config
│   │
│   ├── constants/                      # App constants
│   │   ├── app_constants.dart         # General constants
│   │   ├── api_constants.dart         # API endpoints
│   │   ├── asset_constants.dart       # Asset paths
│   │   ├── storage_keys.dart          # Storage keys
│   │   └── animation_constants.dart   # Animation durations
│   │
│   ├── errors/                         # Error handling
│   │   ├── exceptions.dart            # Custom exceptions
│   │   ├── failures.dart              # Failure classes
│   │   └── error_handler.dart         # Global error handler
│   │
│   ├── extensions/                     # Dart extensions
│   │   ├── context_extensions.dart    # BuildContext extensions
│   │   ├── string_extensions.dart     # String extensions
│   │   ├── datetime_extensions.dart   # DateTime extensions
│   │   └── num_extensions.dart        # Number extensions
│   │
│   ├── utils/                          # Utilities
│   │   ├── validators.dart            # Input validators
│   │   ├── formatters.dart            # Data formatters
│   │   ├── debouncer.dart             # Debounce utility
│   │   ├── logger.dart                # Logging utility
│   │   └── audio_utils.dart           # Audio helpers
│   │
│   └── theme/                          # App theming
│       ├── app_theme.dart             # Theme configuration
│       ├── app_colors.dart            # Color palette
│       ├── app_typography.dart        # Text styles
│       ├── app_spacing.dart           # Spacing constants
│       └── app_shadows.dart           # Shadow styles
│
├── data/                               # Data layer
│   ├── datasources/                    # Data sources
│   │   ├── remote/                    # API data sources
│   │   │   ├── auth_remote_datasource.dart
│   │   │   ├── user_remote_datasource.dart
│   │   │   ├── conversation_remote_datasource.dart
│   │   │   ├── content_remote_datasource.dart
│   │   │   ├── progress_remote_datasource.dart
│   │   │   ├── gamification_remote_datasource.dart
│   │   │   └── payment_remote_datasource.dart
│   │   │
│   │   └── local/                     # Local data sources
│   │       ├── auth_local_datasource.dart
│   │       ├── user_local_datasource.dart
│   │       ├── conversation_local_datasource.dart
│   │       ├── content_local_datasource.dart
│   │       └── settings_local_datasource.dart
│   │
│   ├── models/                         # Data models (DTOs)
│   │   ├── auth/
│   │   │   ├── login_request.dart
│   │   │   ├── login_response.dart
│   │   │   ├── register_request.dart
│   │   │   └── token_model.dart
│   │   │
│   │   ├── user/
│   │   │   ├── user_model.dart
│   │   │   ├── user_profile_model.dart
│   │   │   └── user_preferences_model.dart
│   │   │
│   │   ├── conversation/
│   │   │   ├── conversation_model.dart
│   │   │   ├── message_model.dart
│   │   │   └── feedback_model.dart
│   │   │
│   │   ├── content/
│   │   │   ├── topic_model.dart
│   │   │   ├── scenario_model.dart
│   │   │   └── lesson_model.dart
│   │   │
│   │   ├── progress/
│   │   │   ├── progress_model.dart
│   │   │   ├── daily_stats_model.dart
│   │   │   └── skill_model.dart
│   │   │
│   │   └── gamification/
│   │       ├── achievement_model.dart
│   │       ├── leaderboard_model.dart
│   │       └── streak_model.dart
│   │
│   ├── repositories/                   # Repository implementations
│   │   ├── auth_repository_impl.dart
│   │   ├── user_repository_impl.dart
│   │   ├── conversation_repository_impl.dart
│   │   ├── content_repository_impl.dart
│   │   ├── progress_repository_impl.dart
│   │   ├── gamification_repository_impl.dart
│   │   └── payment_repository_impl.dart
│   │
│   └── mappers/                        # Model to Entity mappers
│       ├── user_mapper.dart
│       ├── conversation_mapper.dart
│       └── content_mapper.dart
│
├── domain/                             # Domain layer (business logic)
│   ├── entities/                       # Business entities
│   │   ├── user.dart
│   │   ├── conversation.dart
│   │   ├── message.dart
│   │   ├── feedback.dart
│   │   ├── topic.dart
│   │   ├── scenario.dart
│   │   ├── progress.dart
│   │   └── achievement.dart
│   │
│   ├── repositories/                   # Repository interfaces
│   │   ├── auth_repository.dart
│   │   ├── user_repository.dart
│   │   ├── conversation_repository.dart
│   │   ├── content_repository.dart
│   │   ├── progress_repository.dart
│   │   ├── gamification_repository.dart
│   │   └── payment_repository.dart
│   │
│   └── usecases/                       # Use cases (optional)
│       ├── auth/
│       │   ├── login_usecase.dart
│       │   ├── register_usecase.dart
│       │   └── logout_usecase.dart
│       │
│       └── conversation/
│           ├── start_conversation_usecase.dart
│           └── end_conversation_usecase.dart
│
├── presentation/                       # UI layer
│   ├── providers/                      # Riverpod providers
│   │   ├── auth/
│   │   │   ├── auth_provider.dart
│   │   │   ├── auth_state.dart
│   │   │   └── auth_provider.g.dart
│   │   │
│   │   ├── user/
│   │   │   ├── user_provider.dart
│   │   │   └── user_provider.g.dart
│   │   │
│   │   ├── conversation/
│   │   │   ├── conversation_provider.dart
│   │   │   ├── conversation_state.dart
│   │   │   ├── active_conversation_provider.dart
│   │   │   └── conversation_provider.g.dart
│   │   │
│   │   ├── content/
│   │   │   ├── topics_provider.dart
│   │   │   ├── scenarios_provider.dart
│   │   │   └── content_provider.g.dart
│   │   │
│   │   ├── progress/
│   │   │   ├── progress_provider.dart
│   │   │   └── progress_provider.g.dart
│   │   │
│   │   ├── gamification/
│   │   │   ├── gamification_provider.dart
│   │   │   ├── leaderboard_provider.dart
│   │   │   └── gamification_provider.g.dart
│   │   │
│   │   ├── settings/
│   │   │   ├── settings_provider.dart
│   │   │   └── theme_provider.dart
│   │   │
│   │   └── core/
│   │       ├── connectivity_provider.dart
│   │       └── app_lifecycle_provider.dart
│   │
│   ├── screens/                        # App screens
│   │   ├── splash/
│   │   │   └── splash_screen.dart
│   │   │
│   │   ├── onboarding/
│   │   │   ├── onboarding_screen.dart
│   │   │   └── widgets/
│   │   │       ├── onboarding_page.dart
│   │   │       └── page_indicator.dart
│   │   │
│   │   ├── auth/
│   │   │   ├── login_screen.dart
│   │   │   ├── register_screen.dart
│   │   │   ├── forgot_password_screen.dart
│   │   │   ├── otp_verification_screen.dart
│   │   │   └── widgets/
│   │   │       ├── social_login_buttons.dart
│   │   │       ├── phone_input_field.dart
│   │   │       └── otp_input.dart
│   │   │
│   │   ├── home/
│   │   │   ├── home_screen.dart
│   │   │   └── widgets/
│   │   │       ├── daily_progress_card.dart
│   │   │       ├── streak_widget.dart
│   │   │       ├── quick_actions.dart
│   │   │       ├── recent_conversations.dart
│   │   │       └── daily_challenge_card.dart
│   │   │
│   │   ├── conversation/
│   │   │   ├── topic_selection_screen.dart
│   │   │   ├── scenario_selection_screen.dart
│   │   │   ├── conversation_screen.dart
│   │   │   ├── conversation_summary_screen.dart
│   │   │   └── widgets/
│   │   │       ├── topic_card.dart
│   │   │       ├── scenario_card.dart
│   │   │       ├── chat_bubble.dart
│   │   │       ├── voice_input_button.dart
│   │   │       ├── audio_visualizer.dart
│   │   │       ├── transcript_view.dart
│   │   │       ├── feedback_card.dart
│   │   │       └── ai_avatar.dart
│   │   │
│   │   ├── progress/
│   │   │   ├── progress_screen.dart
│   │   │   ├── skill_detail_screen.dart
│   │   │   └── widgets/
│   │   │       ├── skill_chart.dart
│   │   │       ├── progress_timeline.dart
│   │   │       ├── level_indicator.dart
│   │   │       └── stats_card.dart
│   │   │
│   │   ├── history/
│   │   │   ├── conversation_history_screen.dart
│   │   │   ├── conversation_detail_screen.dart
│   │   │   └── widgets/
│   │   │       └── conversation_list_tile.dart
│   │   │
│   │   ├── achievements/
│   │   │   ├── achievements_screen.dart
│   │   │   └── widgets/
│   │   │       ├── achievement_card.dart
│   │   │       └── achievement_badge.dart
│   │   │
│   │   ├── leaderboard/
│   │   │   ├── leaderboard_screen.dart
│   │   │   └── widgets/
│   │   │       ├── leaderboard_tile.dart
│   │   │       └── rank_badge.dart
│   │   │
│   │   ├── subscription/
│   │   │   ├── subscription_screen.dart
│   │   │   ├── payment_screen.dart
│   │   │   └── widgets/
│   │   │       ├── plan_card.dart
│   │   │       └── feature_list.dart
│   │   │
│   │   ├── profile/
│   │   │   ├── profile_screen.dart
│   │   │   ├── edit_profile_screen.dart
│   │   │   └── widgets/
│   │   │       ├── profile_header.dart
│   │   │       └── stats_summary.dart
│   │   │
│   │   └── settings/
│   │       ├── settings_screen.dart
│   │       ├── notification_settings_screen.dart
│   │       ├── learning_preferences_screen.dart
│   │       └── widgets/
│   │           └── settings_tile.dart
│   │
│   ├── widgets/                        # Shared widgets
│   │   ├── buttons/
│   │   │   ├── primary_button.dart
│   │   │   ├── secondary_button.dart
│   │   │   ├── icon_button.dart
│   │   │   └── loading_button.dart
│   │   │
│   │   ├── inputs/
│   │   │   ├── app_text_field.dart
│   │   │   ├── password_field.dart
│   │   │   ├── search_field.dart
│   │   │   └── dropdown_field.dart
│   │   │
│   │   ├── cards/
│   │   │   ├── app_card.dart
│   │   │   └── gradient_card.dart
│   │   │
│   │   ├── feedback/
│   │   │   ├── loading_indicator.dart
│   │   │   ├── error_view.dart
│   │   │   ├── empty_state.dart
│   │   │   └── snackbar.dart
│   │   │
│   │   ├── dialogs/
│   │   │   ├── confirm_dialog.dart
│   │   │   ├── loading_dialog.dart
│   │   │   └── bottom_sheet.dart
│   │   │
│   │   ├── layout/
│   │   │   ├── app_scaffold.dart
│   │   │   ├── safe_area_wrapper.dart
│   │   │   └── responsive_builder.dart
│   │   │
│   │   └── animations/
│   │       ├── fade_animation.dart
│   │       ├── slide_animation.dart
│   │       └── pulse_animation.dart
│   │
│   └── navigation/                     # Navigation
│       ├── app_router.dart            # GoRouter configuration
│       ├── routes.dart                # Route names/paths
│       └── guards/
│           ├── auth_guard.dart        # Authentication guard
│           └── subscription_guard.dart # Premium content guard
│
├── services/                           # Application services
│   ├── api/                            # API services
│   │   ├── api_client.dart            # Dio configuration
│   │   ├── api_interceptors.dart      # Request/response interceptors
│   │   ├── auth_api_service.dart
│   │   ├── user_api_service.dart
│   │   ├── conversation_api_service.dart
│   │   ├── content_api_service.dart
│   │   ├── progress_api_service.dart
│   │   ├── gamification_api_service.dart
│   │   └── payment_api_service.dart
│   │
│   ├── websocket/                      # WebSocket services
│   │   ├── websocket_client.dart      # WebSocket connection
│   │   ├── websocket_events.dart      # Event definitions
│   │   └── conversation_socket.dart   # Conversation WebSocket
│   │
│   ├── audio/                          # Audio services
│   │   ├── audio_service.dart         # Main audio service
│   │   ├── audio_recorder.dart        # Recording functionality
│   │   ├── audio_player.dart          # Playback functionality
│   │   ├── audio_processor.dart       # Processing (VAD, encoding)
│   │   └── permission_service.dart    # Audio permissions
│   │
│   ├── storage/                        # Storage services
│   │   ├── secure_storage_service.dart # Secure storage
│   │   ├── local_storage_service.dart  # Hive storage
│   │   └── cache_service.dart          # Caching
│   │
│   ├── notification/                   # Notification services
│   │   ├── push_notification_service.dart
│   │   └── local_notification_service.dart
│   │
│   └── analytics/                      # Analytics services
│       ├── analytics_service.dart
│       └── crash_reporting_service.dart
│
└── l10n/                               # Localization
    ├── app_en.arb                     # English strings
    ├── app_hi.arb                     # Hindi strings
    └── l10n.dart                      # Localization config
```

---

## 3. File Purposes & Responsibilities

### 3.1 Entry Points

| File | Purpose |
|------|---------|
| `main.dart` | Entry point, calls bootstrap |
| `bootstrap.dart` | Initialize Firebase, Hive, error handling |
| `app.dart` | MaterialApp with providers, theme, router |

### 3.2 Core Layer

| Directory | Purpose |
|-----------|---------|
| `core/config/` | Environment configuration, Firebase options |
| `core/constants/` | App-wide constants (API endpoints, keys) |
| `core/errors/` | Exception and failure handling |
| `core/extensions/` | Dart extension methods |
| `core/utils/` | Helper utilities |
| `core/theme/` | Design system (colors, typography, spacing) |

### 3.3 Data Layer

| Directory | Purpose |
|-----------|---------|
| `data/datasources/remote/` | API calls using Retrofit |
| `data/datasources/local/` | Local storage operations |
| `data/models/` | DTOs with JSON serialization |
| `data/repositories/` | Repository implementations |
| `data/mappers/` | Convert models to entities |

### 3.4 Domain Layer

| Directory | Purpose |
|-----------|---------|
| `domain/entities/` | Clean business objects |
| `domain/repositories/` | Repository interfaces |
| `domain/usecases/` | Single-purpose business operations |

### 3.5 Presentation Layer

| Directory | Purpose |
|-----------|---------|
| `presentation/providers/` | Riverpod state management |
| `presentation/screens/` | Full screen pages |
| `presentation/widgets/` | Reusable UI components |
| `presentation/navigation/` | Routing configuration |

### 3.6 Services Layer

| Directory | Purpose |
|-----------|---------|
| `services/api/` | HTTP client and API services |
| `services/websocket/` | Real-time WebSocket handling |
| `services/audio/` | Recording, playback, processing |
| `services/storage/` | Local persistence |
| `services/notification/` | Push and local notifications |
| `services/analytics/` | Tracking and crash reporting |

---

## 4. State Management Architecture

### 4.1 Riverpod Provider Types

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         RIVERPOD PROVIDER ARCHITECTURE                           │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   Service Providers │    │  Repository Provider│    │   State Providers   │
│   (Singletons)      │    │   (Data Access)     │    │   (UI State)        │
├─────────────────────┤    ├─────────────────────┤    ├─────────────────────┤
│                     │    │                     │    │                     │
│ • apiClientProvider │───►│ • authRepoProvider  │───►│ • authStateProvider │
│ • storageProvider   │    │ • userRepoProvider  │    │ • userProvider      │
│ • audioProvider     │    │ • convRepoProvider  │    │ • conversationProv  │
│ • wsClientProvider  │    │                     │    │ • progressProvider  │
│                     │    │                     │    │                     │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
```

### 4.2 Provider Examples

```dart
// Service Provider (singleton)
@riverpod
ApiClient apiClient(ApiClientRef ref) {
  return ApiClient(ref);
}

// Repository Provider
@riverpod
AuthRepository authRepository(AuthRepositoryRef ref) {
  return AuthRepositoryImpl(
    remoteDataSource: ref.watch(authRemoteDataSourceProvider),
    localDataSource: ref.watch(authLocalDataSourceProvider),
  );
}

// State Notifier Provider
@riverpod
class Auth extends _$Auth {
  @override
  AuthState build() => const AuthState.initial();

  Future<void> login(String email, String password) async {
    state = const AuthState.loading();
    final result = await ref.read(authRepositoryProvider).login(email, password);
    result.fold(
      (failure) => state = AuthState.error(failure.message),
      (user) => state = AuthState.authenticated(user),
    );
  }
}
```

### 4.3 State Classes (Freezed)

```dart
// auth_state.dart
@freezed
class AuthState with _$AuthState {
  const factory AuthState.initial() = _Initial;
  const factory AuthState.loading() = _Loading;
  const factory AuthState.authenticated(User user) = _Authenticated;
  const factory AuthState.unauthenticated() = _Unauthenticated;
  const factory AuthState.error(String message) = _Error;
}
```

---

## 5. Screen & Navigation Structure

### 5.1 App Navigation Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              APP NAVIGATION FLOW                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

                                ┌─────────────┐
                                │   Splash    │
                                │   Screen    │
                                └──────┬──────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    │                  │                  │
              (First Launch)     (Not Logged In)    (Logged In)
                    │                  │                  │
                    ▼                  ▼                  ▼
            ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
            │ Onboarding  │───►│   Login     │───►│    Home     │
            │   Screen    │    │   Screen    │    │   Screen    │
            └─────────────┘    └──────┬──────┘    └──────┬──────┘
                                      │                  │
                               ┌──────┴──────┐           │
                               │             │           │
                               ▼             ▼           │
                        ┌──────────┐  ┌──────────┐      │
                        │ Register │  │  Forgot  │      │
                        │  Screen  │  │ Password │      │
                        └──────────┘  └──────────┘      │
                                                        │
┌───────────────────────────────────────────────────────┼───────────────────────┐
│                            MAIN APP (Bottom Nav)      │                       │
├───────────────────────────────────────────────────────┼───────────────────────┤
│                                                       │                       │
│  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐        │
│  │  Home   │   │ Topics  │   │Progress │   │Achieve- │   │ Profile │        │
│  │         │   │         │   │         │   │  ments  │   │         │        │
│  └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘        │
│       │             │             │             │             │              │
│       │        ┌────┴────┐   ┌────┴────┐        │        ┌────┴────┐        │
│       │        │Scenarios│   │ Skill   │        │        │Settings │        │
│       │        │ Screen  │   │ Detail  │        │        │ Screen  │        │
│       │        └────┬────┘   └─────────┘        │        └─────────┘        │
│       │             │                           │                            │
│       │        ┌────┴────┐                      │                            │
│       │        │Conversa-│◄─────────────────────┘                            │
│       │        │  tion   │        (Start from achievement)                   │
│       │        │ Screen  │                                                   │
│       │        └────┬────┘                                                   │
│       │             │                                                        │
│       │        ┌────┴────┐                                                   │
│       │        │ Summary │                                                   │
│       │        │ Screen  │                                                   │
│       │        └─────────┘                                                   │
│       │                                                                      │
│       └───────► History ───► Conversation Detail                            │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Route Definitions

```dart
// routes.dart
abstract class AppRoutes {
  // Auth routes
  static const splash = '/';
  static const onboarding = '/onboarding';
  static const login = '/login';
  static const register = '/register';
  static const forgotPassword = '/forgot-password';
  static const otpVerification = '/otp-verification';

  // Main routes (with bottom nav)
  static const home = '/home';
  static const topics = '/topics';
  static const progress = '/progress';
  static const achievements = '/achievements';
  static const profile = '/profile';

  // Conversation routes
  static const scenarios = '/topics/:topicId/scenarios';
  static const conversation = '/conversation/:sessionId';
  static const conversationSummary = '/conversation/:sessionId/summary';

  // Detail routes
  static const skillDetail = '/progress/skill/:skillId';
  static const conversationHistory = '/history';
  static const conversationDetail = '/history/:conversationId';

  // Settings routes
  static const settings = '/settings';
  static const notificationSettings = '/settings/notifications';
  static const learningPreferences = '/settings/learning';

  // Premium routes
  static const subscription = '/subscription';
  static const payment = '/payment';

  // Other
  static const leaderboard = '/leaderboard';
  static const editProfile = '/profile/edit';
}
```

---

## 6. Theming & Design System

### 6.1 Color Palette

```dart
// app_colors.dart
abstract class AppColors {
  // Primary
  static const primary = Color(0xFF6366F1);      // Indigo
  static const primaryLight = Color(0xFF818CF8);
  static const primaryDark = Color(0xFF4F46E5);

  // Secondary
  static const secondary = Color(0xFF10B981);    // Emerald
  static const secondaryLight = Color(0xFF34D399);
  static const secondaryDark = Color(0xFF059669);

  // Accent
  static const accent = Color(0xFFF59E0B);       // Amber

  // Feedback
  static const success = Color(0xFF22C55E);
  static const warning = Color(0xFFF59E0B);
  static const error = Color(0xFFEF4444);
  static const info = Color(0xFF3B82F6);

  // Neutrals (Light Mode)
  static const white = Color(0xFFFFFFFF);
  static const background = Color(0xFFF8FAFC);
  static const surface = Color(0xFFFFFFFF);
  static const border = Color(0xFFE2E8F0);

  // Text (Light Mode)
  static const textPrimary = Color(0xFF1E293B);
  static const textSecondary = Color(0xFF64748B);
  static const textTertiary = Color(0xFF94A3B8);
  static const textInverse = Color(0xFFFFFFFF);

  // Neutrals (Dark Mode)
  static const backgroundDark = Color(0xFF0F172A);
  static const surfaceDark = Color(0xFF1E293B);
  static const borderDark = Color(0xFF334155);

  // Text (Dark Mode)
  static const textPrimaryDark = Color(0xFFF1F5F9);
  static const textSecondaryDark = Color(0xFF94A3B8);

  // Skill Colors
  static const pronunciation = Color(0xFF8B5CF6);  // Purple
  static const grammar = Color(0xFF06B6D4);        // Cyan
  static const vocabulary = Color(0xFFF97316);     // Orange
  static const fluency = Color(0xFFEC4899);        // Pink
}
```

### 6.2 Typography

```dart
// app_typography.dart
abstract class AppTypography {
  static const fontFamily = 'Inter';

  // Display
  static const displayLarge = TextStyle(
    fontFamily: fontFamily,
    fontSize: 32,
    fontWeight: FontWeight.bold,
    height: 1.2,
  );

  // Headlines
  static const headlineLarge = TextStyle(
    fontFamily: fontFamily,
    fontSize: 24,
    fontWeight: FontWeight.bold,
    height: 1.3,
  );

  static const headlineMedium = TextStyle(
    fontFamily: fontFamily,
    fontSize: 20,
    fontWeight: FontWeight.w600,
    height: 1.3,
  );

  static const headlineSmall = TextStyle(
    fontFamily: fontFamily,
    fontSize: 18,
    fontWeight: FontWeight.w600,
    height: 1.4,
  );

  // Body
  static const bodyLarge = TextStyle(
    fontFamily: fontFamily,
    fontSize: 16,
    fontWeight: FontWeight.normal,
    height: 1.5,
  );

  static const bodyMedium = TextStyle(
    fontFamily: fontFamily,
    fontSize: 14,
    fontWeight: FontWeight.normal,
    height: 1.5,
  );

  static const bodySmall = TextStyle(
    fontFamily: fontFamily,
    fontSize: 12,
    fontWeight: FontWeight.normal,
    height: 1.5,
  );

  // Labels
  static const labelLarge = TextStyle(
    fontFamily: fontFamily,
    fontSize: 14,
    fontWeight: FontWeight.w500,
    height: 1.4,
  );

  static const labelSmall = TextStyle(
    fontFamily: fontFamily,
    fontSize: 11,
    fontWeight: FontWeight.w500,
    height: 1.4,
    letterSpacing: 0.5,
  );

  // Button
  static const button = TextStyle(
    fontFamily: fontFamily,
    fontSize: 16,
    fontWeight: FontWeight.w600,
    height: 1.2,
  );
}
```

### 6.3 Spacing

```dart
// app_spacing.dart
abstract class AppSpacing {
  static const double xs = 4;
  static const double sm = 8;
  static const double md = 16;
  static const double lg = 24;
  static const double xl = 32;
  static const double xxl = 48;
  static const double xxxl = 64;

  // Screen padding
  static const screenPadding = EdgeInsets.symmetric(horizontal: md);
  static const screenPaddingLarge = EdgeInsets.symmetric(horizontal: lg);

  // Card padding
  static const cardPadding = EdgeInsets.all(md);
  static const cardPaddingSmall = EdgeInsets.all(sm);

  // Border radius
  static const radiusSm = 8.0;
  static const radiusMd = 12.0;
  static const radiusLg = 16.0;
  static const radiusXl = 24.0;
  static const radiusFull = 999.0;
}
```

---

## 7. Testing Strategy

### 7.1 Test Structure

```
test/
├── unit/                          # Unit tests
│   ├── core/
│   │   └── utils/
│   │       └── validators_test.dart
│   │
│   ├── data/
│   │   ├── models/
│   │   │   └── user_model_test.dart
│   │   └── repositories/
│   │       └── auth_repository_test.dart
│   │
│   └── domain/
│       └── usecases/
│           └── login_usecase_test.dart
│
├── widget/                        # Widget tests
│   ├── widgets/
│   │   ├── buttons/
│   │   │   └── primary_button_test.dart
│   │   └── inputs/
│   │       └── app_text_field_test.dart
│   │
│   └── screens/
│       ├── auth/
│       │   └── login_screen_test.dart
│       └── home/
│           └── home_screen_test.dart
│
├── integration/                   # Integration tests
│   └── auth_flow_test.dart
│
└── golden/                        # Golden (snapshot) tests
    └── screens/
        └── home_screen_golden_test.dart

integration_test/                  # E2E tests
└── app_test.dart
```

### 7.2 Test Examples

```dart
// Unit test example
void main() {
  group('AuthRepository', () {
    late AuthRepository repository;
    late MockAuthRemoteDataSource mockRemote;
    late MockAuthLocalDataSource mockLocal;

    setUp(() {
      mockRemote = MockAuthRemoteDataSource();
      mockLocal = MockAuthLocalDataSource();
      repository = AuthRepositoryImpl(
        remoteDataSource: mockRemote,
        localDataSource: mockLocal,
      );
    });

    test('login returns user on success', () async {
      when(() => mockRemote.login(any(), any()))
          .thenAnswer((_) async => tLoginResponse);
      when(() => mockLocal.saveToken(any()))
          .thenAnswer((_) async {});

      final result = await repository.login('test@test.com', 'password');

      expect(result.isRight(), true);
    });
  });
}
```

---

## 8. Best Practices

### 8.1 Code Organization

1. **Feature-first structure** for screens
2. **Layered architecture** (data → domain → presentation)
3. **Single responsibility** per file
4. **Consistent naming** conventions

### 8.2 Performance

1. **Use `const` constructors** wherever possible
2. **Cache expensive computations** with `useMemoized`
3. **Lazy load images** with `CachedNetworkImage`
4. **Optimize rebuilds** with `select` on providers

### 8.3 Error Handling

1. **Use Either type** for operation results
2. **Centralized error handling** in interceptors
3. **User-friendly error messages**
4. **Crash reporting** to Sentry

### 8.4 Security

1. **Secure storage** for tokens
2. **Certificate pinning** for API calls
3. **Obfuscation** in release builds
4. **No sensitive data in logs**
