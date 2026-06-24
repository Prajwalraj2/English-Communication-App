# Flutter Frontend Screens & Widgets

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026

---

## Table of Contents

1. [Screen Overview](#1-screen-overview)
2. [Authentication Screens](#2-authentication-screens)
3. [Main App Screens](#3-main-app-screens)
4. [Conversation Screens](#4-conversation-screens)
5. [Shared Widgets](#5-shared-widgets)
6. [Navigation Configuration](#6-navigation-configuration)

---

## 1. Screen Overview

### 1.1 Complete Screen Map

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              ALL APP SCREENS (25)                                │
└─────────────────────────────────────────────────────────────────────────────────┘

AUTH FLOW (6)                    MAIN TABS (5)                 CONVERSATION (4)
├── SplashScreen                 ├── HomeScreen                ├── TopicSelectionScreen
├── OnboardingScreen             ├── TopicsScreen              ├── ScenarioSelectionScreen
├── LoginScreen                  ├── ProgressScreen            ├── ConversationScreen
├── RegisterScreen               ├── AchievementsScreen        └── ConversationSummaryScreen
├── ForgotPasswordScreen         └── ProfileScreen
└── OTPVerificationScreen

DETAIL SCREENS (6)               SETTINGS (4)
├── SkillDetailScreen            ├── SettingsScreen
├── ConversationHistoryScreen    ├── NotificationSettingsScreen
├── ConversationDetailScreen     ├── LearningPreferencesScreen
├── LeaderboardScreen            └── EditProfileScreen
├── SubscriptionScreen
└── PaymentScreen
```

### 1.2 Screen Properties

| Screen | Auth Required | Bottom Nav | AppBar |
|--------|---------------|------------|--------|
| Splash | No | No | No |
| Onboarding | No | No | No |
| Login | No | No | Back |
| Register | No | No | Back |
| Home | Yes | Yes | Custom |
| Topics | Yes | Yes | Standard |
| Progress | Yes | Yes | Standard |
| Achievements | Yes | Yes | Standard |
| Profile | Yes | Yes | Standard |
| Conversation | Yes | No | Custom |
| Summary | Yes | No | Close |

---

## 2. Authentication Screens

### 2.1 Splash Screen

```dart
// presentation/screens/splash/splash_screen.dart

class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});

  @override
  ConsumerState<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends ConsumerState<SplashScreen> {
  @override
  void initState() {
    super.initState();
    _checkAuthStatus();
  }

  Future<void> _checkAuthStatus() async {
    await Future.delayed(const Duration(seconds: 2)); // Show splash

    final hasTokens = await ref.read(secureStorageProvider).hasTokens();
    final hasSeenOnboarding = ref.read(localStorageProvider).getSetting<bool>(
      StorageKeys.hasSeenOnboarding,
      defaultValue: false,
    );

    if (!hasSeenOnboarding!) {
      context.go(AppRoutes.onboarding);
    } else if (hasTokens) {
      // Verify token is valid
      try {
        await ref.read(authProvider.notifier).checkAuthStatus();
        context.go(AppRoutes.home);
      } catch (_) {
        context.go(AppRoutes.login);
      }
    } else {
      context.go(AppRoutes.login);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.primary,
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // App logo
            SvgPicture.asset(
              AssetConstants.logo,
              width: 120,
              height: 120,
              colorFilter: const ColorFilter.mode(
                Colors.white,
                BlendMode.srcIn,
              ),
            ),
            const SizedBox(height: 24),
            // App name
            Text(
              'SpeakEasy',
              style: AppTypography.displayLarge.copyWith(
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Master English with AI',
              style: AppTypography.bodyLarge.copyWith(
                color: Colors.white.withOpacity(0.8),
              ),
            ),
            const SizedBox(height: 48),
            const CircularProgressIndicator(
              color: Colors.white,
              strokeWidth: 2,
            ),
          ],
        ),
      ),
    );
  }
}
```

### 2.2 Login Screen

```dart
// presentation/screens/auth/login_screen.dart

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _obscurePassword = true;

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _handleLogin() async {
    if (!_formKey.currentState!.validate()) return;

    await ref.read(authProvider.notifier).login(
      email: _emailController.text.trim(),
      password: _passwordController.text,
    );
  }

  Future<void> _handleGoogleLogin() async {
    await ref.read(authProvider.notifier).loginWithGoogle();
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);

    ref.listen(authProvider, (previous, next) {
      next.maybeWhen(
        authenticated: (_) => context.go(AppRoutes.home),
        error: (message) => context.showSnackBar(message, isError: true),
        orElse: () {},
      );
    });

    return Scaffold(
      appBar: AppBar(
        title: const Text('Login'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: AppSpacing.screenPadding,
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const SizedBox(height: 32),

                // Header
                Text(
                  'Welcome Back!',
                  style: AppTypography.headlineLarge,
                ),
                const SizedBox(height: 8),
                Text(
                  'Login to continue your learning journey',
                  style: AppTypography.bodyMedium.copyWith(
                    color: AppColors.textSecondary,
                  ),
                ),

                const SizedBox(height: 40),

                // Email field
                AppTextField(
                  controller: _emailController,
                  label: 'Email',
                  hint: 'Enter your email',
                  keyboardType: TextInputType.emailAddress,
                  prefixIcon: Icons.email_outlined,
                  validator: Validators.email,
                ),

                const SizedBox(height: 16),

                // Password field
                AppTextField(
                  controller: _passwordController,
                  label: 'Password',
                  hint: 'Enter your password',
                  obscureText: _obscurePassword,
                  prefixIcon: Icons.lock_outlined,
                  suffixIcon: IconButton(
                    icon: Icon(
                      _obscurePassword ? Icons.visibility_off : Icons.visibility,
                    ),
                    onPressed: () {
                      setState(() => _obscurePassword = !_obscurePassword);
                    },
                  ),
                  validator: Validators.password,
                ),

                const SizedBox(height: 8),

                // Forgot password
                Align(
                  alignment: Alignment.centerRight,
                  child: TextButton(
                    onPressed: () => context.push(AppRoutes.forgotPassword),
                    child: const Text('Forgot Password?'),
                  ),
                ),

                const SizedBox(height: 24),

                // Login button
                PrimaryButton(
                  text: 'Login',
                  onPressed: _handleLogin,
                  isLoading: authState.maybeWhen(
                    loading: () => true,
                    orElse: () => false,
                  ),
                ),

                const SizedBox(height: 24),

                // Divider
                const Row(
                  children: [
                    Expanded(child: Divider()),
                    Padding(
                      padding: EdgeInsets.symmetric(horizontal: 16),
                      child: Text('or continue with'),
                    ),
                    Expanded(child: Divider()),
                  ],
                ),

                const SizedBox(height: 24),

                // Social login buttons
                SocialLoginButtons(
                  onGooglePressed: _handleGoogleLogin,
                  onApplePressed: () {
                    ref.read(authProvider.notifier).loginWithApple();
                  },
                ),

                const SizedBox(height: 32),

                // Register link
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(
                      "Don't have an account? ",
                      style: AppTypography.bodyMedium,
                    ),
                    TextButton(
                      onPressed: () => context.push(AppRoutes.register),
                      child: const Text('Register'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
```

---

## 3. Main App Screens

### 3.1 Home Screen

```dart
// presentation/screens/home/home_screen.dart

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(userProvider);
    final progress = ref.watch(dailyProgressProvider);
    final streak = ref.watch(streakProvider);

    return Scaffold(
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () async {
            ref.invalidate(dailyProgressProvider);
            ref.invalidate(streakProvider);
          },
          child: CustomScrollView(
            slivers: [
              // Custom app bar with greeting
              SliverToBoxAdapter(
                child: Padding(
                  padding: AppSpacing.screenPadding,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const SizedBox(height: 16),
                      _buildGreeting(user),
                      const SizedBox(height: 24),
                    ],
                  ),
                ),
              ),

              // Streak and daily progress
              SliverToBoxAdapter(
                child: Padding(
                  padding: AppSpacing.screenPadding,
                  child: Row(
                    children: [
                      Expanded(
                        child: StreakWidget(streak: streak),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: DailyProgressCard(progress: progress),
                      ),
                    ],
                  ),
                ),
              ),

              const SliverToBoxAdapter(child: SizedBox(height: 24)),

              // Quick actions
              SliverToBoxAdapter(
                child: Padding(
                  padding: AppSpacing.screenPadding,
                  child: QuickActions(
                    onFreeTalk: () => _startConversation(context, ref, 'free_talk'),
                    onScenario: () => context.push(AppRoutes.topics),
                    onDailyChallenge: () => _startDailyChallenge(context, ref),
                  ),
                ),
              ),

              const SliverToBoxAdapter(child: SizedBox(height: 24)),

              // Daily challenge card
              SliverToBoxAdapter(
                child: Padding(
                  padding: AppSpacing.screenPadding,
                  child: DailyChallengeCard(
                    onTap: () => _startDailyChallenge(context, ref),
                  ),
                ),
              ),

              const SliverToBoxAdapter(child: SizedBox(height: 24)),

              // Recent conversations
              SliverToBoxAdapter(
                child: Padding(
                  padding: AppSpacing.screenPadding,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Recent Conversations',
                            style: AppTypography.headlineSmall,
                          ),
                          TextButton(
                            onPressed: () => context.push(AppRoutes.conversationHistory),
                            child: const Text('See All'),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      const RecentConversations(),
                    ],
                  ),
                ),
              ),

              const SliverToBoxAdapter(child: SizedBox(height: 100)),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildGreeting(AsyncValue<User> userAsync) {
    return userAsync.when(
      data: (user) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            _getGreeting(),
            style: AppTypography.bodyLarge.copyWith(
              color: AppColors.textSecondary,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            user.displayName ?? 'Learner',
            style: AppTypography.headlineLarge,
          ),
        ],
      ),
      loading: () => const ShimmerBox(height: 60, width: 200),
      error: (_, __) => const Text('Welcome!'),
    );
  }

  String _getGreeting() {
    final hour = DateTime.now().hour;
    if (hour < 12) return 'Good Morning 👋';
    if (hour < 17) return 'Good Afternoon 👋';
    return 'Good Evening 👋';
  }

  void _startConversation(BuildContext context, WidgetRef ref, String type) {
    ref.read(activeConversationProvider.notifier).startConversation(
      type: type,
    );
    context.push(AppRoutes.conversation);
  }

  void _startDailyChallenge(BuildContext context, WidgetRef ref) {
    // Start daily challenge conversation
  }
}
```

### 3.2 Home Screen Widgets

```dart
// presentation/screens/home/widgets/streak_widget.dart

class StreakWidget extends StatelessWidget {
  final AsyncValue<Streak> streak;

  const StreakWidget({super.key, required this.streak});

  @override
  Widget build(BuildContext context) {
    return streak.when(
      data: (data) => GradientCard(
        gradient: LinearGradient(
          colors: [
            AppColors.accent,
            AppColors.accent.withOpacity(0.8),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Text('🔥', style: TextStyle(fontSize: 24)),
                const SizedBox(width: 8),
                Text(
                  '${data.currentStreak}',
                  style: AppTypography.headlineLarge.copyWith(
                    color: Colors.white,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              'Day Streak',
              style: AppTypography.bodySmall.copyWith(
                color: Colors.white.withOpacity(0.9),
              ),
            ),
          ],
        ),
      ),
      loading: () => const ShimmerBox(height: 100),
      error: (_, __) => const SizedBox.shrink(),
    );
  }
}

// presentation/screens/home/widgets/daily_progress_card.dart

class DailyProgressCard extends StatelessWidget {
  final AsyncValue<DailyProgress> progress;

  const DailyProgressCard({super.key, required this.progress});

  @override
  Widget build(BuildContext context) {
    return progress.when(
      data: (data) {
        final percentage = data.minutesPracticed / data.dailyGoal;
        return AppCard(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Today\'s Goal',
                style: AppTypography.labelSmall.copyWith(
                  color: AppColors.textSecondary,
                ),
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  Expanded(
                    child: LinearPercentIndicator(
                      lineHeight: 8,
                      percent: percentage.clamp(0.0, 1.0),
                      backgroundColor: AppColors.border,
                      progressColor: AppColors.primary,
                      barRadius: const Radius.circular(4),
                      padding: EdgeInsets.zero,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    '${data.minutesPracticed}/${data.dailyGoal}m',
                    style: AppTypography.labelLarge,
                  ),
                ],
              ),
              if (data.goalMet) ...[
                const SizedBox(height: 8),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: AppColors.success.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(4),
                  ),
                  child: Text(
                    '✓ Goal Complete!',
                    style: AppTypography.labelSmall.copyWith(
                      color: AppColors.success,
                    ),
                  ),
                ),
              ],
            ],
          ),
        );
      },
      loading: () => const ShimmerBox(height: 100),
      error: (_, __) => const SizedBox.shrink(),
    );
  }
}

// presentation/screens/home/widgets/quick_actions.dart

class QuickActions extends StatelessWidget {
  final VoidCallback onFreeTalk;
  final VoidCallback onScenario;
  final VoidCallback onDailyChallenge;

  const QuickActions({
    super.key,
    required this.onFreeTalk,
    required this.onScenario,
    required this.onDailyChallenge,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Start Practicing',
          style: AppTypography.headlineSmall,
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            Expanded(
              child: _ActionCard(
                icon: Icons.chat_bubble_outline,
                label: 'Free Talk',
                color: AppColors.primary,
                onTap: onFreeTalk,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _ActionCard(
                icon: Icons.topic_outlined,
                label: 'Scenarios',
                color: AppColors.secondary,
                onTap: onScenario,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _ActionCard(
                icon: Icons.emoji_events_outlined,
                label: 'Challenge',
                color: AppColors.accent,
                onTap: onDailyChallenge,
              ),
            ),
          ],
        ),
      ],
    );
  }
}

class _ActionCard extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onTap;

  const _ActionCard({
    required this.icon,
    required this.label,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
          border: Border.all(color: color.withOpacity(0.2)),
        ),
        child: Column(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: color.withOpacity(0.2),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: color, size: 24),
            ),
            const SizedBox(height: 8),
            Text(
              label,
              style: AppTypography.labelLarge.copyWith(
                color: color,
              ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }
}
```

---

## 4. Conversation Screens

### 4.1 Conversation Screen (Main)

```dart
// presentation/screens/conversation/conversation_screen.dart

class ConversationScreen extends ConsumerStatefulWidget {
  final String sessionId;

  const ConversationScreen({super.key, required this.sessionId});

  @override
  ConsumerState<ConversationScreen> createState() => _ConversationScreenState();
}

class _ConversationScreenState extends ConsumerState<ConversationScreen>
    with WidgetsBindingObserver {
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _scrollController.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // Pause recording if app goes to background
    if (state == AppLifecycleState.paused) {
      ref.read(activeConversationProvider.notifier).stopRecording();
    }
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final conversationState = ref.watch(activeConversationProvider);

    // Scroll to bottom when new messages arrive
    ref.listen(activeConversationProvider, (previous, next) {
      next.maybeWhen(
        active: (_, messages, __, ___, ____) {
          _scrollToBottom();
        },
        orElse: () {},
      );
    });

    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: _buildAppBar(context, conversationState),
      body: conversationState.when(
        initial: () => const SizedBox.shrink(),
        loading: () => const Center(child: CircularProgressIndicator()),
        active: (sessionId, messages, isRecording, isAISpeaking, partialTranscript) {
          return Column(
            children: [
              // Messages list
              Expanded(
                child: ListView.builder(
                  controller: _scrollController,
                  padding: const EdgeInsets.all(16),
                  itemCount: messages.length + (partialTranscript != null ? 1 : 0),
                  itemBuilder: (context, index) {
                    if (index == messages.length && partialTranscript != null) {
                      return ChatBubble(
                        message: Message.user(text: partialTranscript),
                        isPartial: true,
                      );
                    }
                    return ChatBubble(message: messages[index]);
                  },
                ),
              ),

              // AI Speaking indicator
              if (isAISpeaking) const AIAvatarSpeaking(),

              // Input area
              _buildInputArea(isRecording, isAISpeaking),
            ],
          );
        },
        ended: (_, summary) {
          // Navigate to summary
          WidgetsBinding.instance.addPostFrameCallback((_) {
            context.go('${AppRoutes.conversation}/${widget.sessionId}/summary');
          });
          return const SizedBox.shrink();
        },
        error: (message) => ErrorView(
          message: message,
          onRetry: () {
            ref.read(activeConversationProvider.notifier).startConversation(
              type: 'free_talk',
            );
          },
        ),
      ),
    );
  }

  PreferredSizeWidget _buildAppBar(BuildContext context, ActiveConversationState state) {
    return AppBar(
      backgroundColor: Colors.transparent,
      elevation: 0,
      leading: IconButton(
        icon: const Icon(Icons.close),
        onPressed: () => _showExitDialog(context),
      ),
      title: state.maybeWhen(
        active: (_, __, ___, ____, _____) => const Text('Conversation'),
        orElse: () => null,
      ),
      actions: [
        IconButton(
          icon: const Icon(Icons.more_vert),
          onPressed: () => _showOptionsSheet(context),
        ),
      ],
    );
  }

  Widget _buildInputArea(bool isRecording, bool isAISpeaking) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        boxShadow: [AppShadows.small],
      ),
      child: SafeArea(
        top: false,
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Voice input button
            VoiceInputButton(
              isRecording: isRecording,
              isDisabled: isAISpeaking,
              onPressed: () {
                if (isRecording) {
                  ref.read(activeConversationProvider.notifier).stopRecording();
                } else {
                  ref.read(activeConversationProvider.notifier).startRecording();
                }
              },
            ),
          ],
        ),
      ),
    );
  }

  void _showExitDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (context) => ConfirmDialog(
        title: 'End Conversation?',
        message: 'Are you sure you want to end this conversation?',
        confirmText: 'End',
        cancelText: 'Continue',
        onConfirm: () {
          ref.read(activeConversationProvider.notifier).endConversation();
          context.go(AppRoutes.home);
        },
      ),
    );
  }

  void _showOptionsSheet(BuildContext context) {
    showModalBottomSheet(
      context: context,
      builder: (context) => Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          ListTile(
            leading: const Icon(Icons.speed),
            title: const Text('AI Voice Speed'),
            onTap: () => _showSpeedSelector(context),
          ),
          ListTile(
            leading: const Icon(Icons.closed_caption),
            title: const Text('Toggle Transcript'),
            onTap: () {
              // Toggle transcript visibility
              Navigator.pop(context);
            },
          ),
        ],
      ),
    );
  }
}
```

### 4.2 Conversation Widgets

```dart
// presentation/screens/conversation/widgets/chat_bubble.dart

class ChatBubble extends StatelessWidget {
  final Message message;
  final bool isPartial;

  const ChatBubble({
    super.key,
    required this.message,
    this.isPartial = false,
  });

  @override
  Widget build(BuildContext context) {
    final isUser = message.role == MessageRole.user;

    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        mainAxisAlignment: isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          if (!isUser) ...[
            const AIAvatar(size: 32),
            const SizedBox(width: 8),
          ],
          Flexible(
            child: Column(
              crossAxisAlignment:
                  isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                  decoration: BoxDecoration(
                    color: isUser ? AppColors.primary : AppColors.surface,
                    borderRadius: BorderRadius.only(
                      topLeft: const Radius.circular(16),
                      topRight: const Radius.circular(16),
                      bottomLeft: Radius.circular(isUser ? 16 : 4),
                      bottomRight: Radius.circular(isUser ? 4 : 16),
                    ),
                    boxShadow: [AppShadows.small],
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        message.text,
                        style: AppTypography.bodyMedium.copyWith(
                          color: isUser ? Colors.white : AppColors.textPrimary,
                          fontStyle: isPartial ? FontStyle.italic : FontStyle.normal,
                        ),
                      ),
                      if (isPartial) ...[
                        const SizedBox(height: 4),
                        Text(
                          'Listening...',
                          style: AppTypography.bodySmall.copyWith(
                            color: Colors.white.withOpacity(0.7),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                if (!isUser && message.audioUrl != null) ...[
                  const SizedBox(height: 4),
                  _PlaybackButton(audioUrl: message.audioUrl!),
                ],
                if (message.feedback != null) ...[
                  const SizedBox(height: 8),
                  FeedbackCard(feedback: message.feedback!),
                ],
              ],
            ),
          ),
          if (isUser) const SizedBox(width: 8),
        ],
      ),
    );
  }
}

// presentation/screens/conversation/widgets/voice_input_button.dart

class VoiceInputButton extends StatelessWidget {
  final bool isRecording;
  final bool isDisabled;
  final VoidCallback onPressed;

  const VoiceInputButton({
    super.key,
    required this.isRecording,
    required this.isDisabled,
    required this.onPressed,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: isDisabled ? null : onPressed,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        width: isRecording ? 80 : 64,
        height: isRecording ? 80 : 64,
        decoration: BoxDecoration(
          color: isDisabled
              ? AppColors.textTertiary
              : isRecording
                  ? AppColors.error
                  : AppColors.primary,
          shape: BoxShape.circle,
          boxShadow: [
            BoxShadow(
              color: (isRecording ? AppColors.error : AppColors.primary)
                  .withOpacity(0.3),
              blurRadius: isRecording ? 20 : 10,
              spreadRadius: isRecording ? 5 : 2,
            ),
          ],
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            if (isRecording)
              const PulseAnimation(
                child: SizedBox(width: 100, height: 100),
              ),
            Icon(
              isRecording ? Icons.stop : Icons.mic,
              color: Colors.white,
              size: 32,
            ),
          ],
        ),
      ),
    );
  }
}

// presentation/screens/conversation/widgets/audio_visualizer.dart

class AudioVisualizer extends ConsumerWidget {
  const AudioVisualizer({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final audioLevel = ref.watch(audioLevelProvider);

    return SizedBox(
      height: 40,
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: List.generate(20, (index) {
          final barHeight = audioLevel.maybeWhen(
            data: (level) => (level * 40 * _getBarMultiplier(index)).clamp(4.0, 40.0),
            orElse: () => 4.0,
          );

          return AnimatedContainer(
            duration: const Duration(milliseconds: 50),
            width: 3,
            height: barHeight,
            margin: const EdgeInsets.symmetric(horizontal: 1),
            decoration: BoxDecoration(
              color: AppColors.primary,
              borderRadius: BorderRadius.circular(2),
            ),
          );
        }),
      ),
    );
  }

  double _getBarMultiplier(int index) {
    // Create a wave pattern
    final center = 10;
    final distance = (index - center).abs();
    return 1.0 - (distance / center) * 0.5;
  }
}

// presentation/screens/conversation/widgets/feedback_card.dart

class FeedbackCard extends StatelessWidget {
  final MessageFeedback feedback;

  const FeedbackCard({super.key, required this.feedback});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.background,
        borderRadius: BorderRadius.circular(AppSpacing.radiusSm),
        border: Border.all(color: AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (feedback.pronunciation != null) ...[
            _FeedbackRow(
              icon: Icons.record_voice_over,
              label: 'Pronunciation',
              score: feedback.pronunciation!.score,
              color: AppColors.pronunciation,
            ),
            if (feedback.pronunciation!.issues.isNotEmpty) ...[
              const SizedBox(height: 8),
              ...feedback.pronunciation!.issues.map(
                (issue) => _IssueChip(
                  word: issue.word,
                  suggestion: issue.suggestion,
                ),
              ),
            ],
          ],
          if (feedback.grammar != null) ...[
            const SizedBox(height: 8),
            _FeedbackRow(
              icon: Icons.spellcheck,
              label: 'Grammar',
              score: feedback.grammar!.score,
              color: AppColors.grammar,
            ),
            if (feedback.grammar!.corrections.isNotEmpty) ...[
              const SizedBox(height: 8),
              ...feedback.grammar!.corrections.map(
                (correction) => _CorrectionChip(
                  original: correction.original,
                  corrected: correction.corrected,
                ),
              ),
            ],
          ],
        ],
      ),
    );
  }
}

class _FeedbackRow extends StatelessWidget {
  final IconData icon;
  final String label;
  final int score;
  final Color color;

  const _FeedbackRow({
    required this.icon,
    required this.label,
    required this.score,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(icon, size: 16, color: color),
        const SizedBox(width: 4),
        Text(label, style: AppTypography.labelSmall),
        const Spacer(),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
          decoration: BoxDecoration(
            color: _getScoreColor(score).withOpacity(0.1),
            borderRadius: BorderRadius.circular(4),
          ),
          child: Text(
            '$score%',
            style: AppTypography.labelSmall.copyWith(
              color: _getScoreColor(score),
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
      ],
    );
  }

  Color _getScoreColor(int score) {
    if (score >= 80) return AppColors.success;
    if (score >= 60) return AppColors.warning;
    return AppColors.error;
  }
}
```

---

## 5. Shared Widgets

### 5.1 Buttons

```dart
// presentation/widgets/buttons/primary_button.dart

class PrimaryButton extends StatelessWidget {
  final String text;
  final VoidCallback? onPressed;
  final bool isLoading;
  final bool isFullWidth;
  final IconData? icon;

  const PrimaryButton({
    super.key,
    required this.text,
    this.onPressed,
    this.isLoading = false,
    this.isFullWidth = true,
    this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: isFullWidth ? double.infinity : null,
      height: 52,
      child: ElevatedButton(
        onPressed: isLoading ? null : onPressed,
        style: ElevatedButton.styleFrom(
          backgroundColor: AppColors.primary,
          foregroundColor: Colors.white,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
          ),
          elevation: 0,
        ),
        child: isLoading
            ? const SizedBox(
                width: 24,
                height: 24,
                child: CircularProgressIndicator(
                  color: Colors.white,
                  strokeWidth: 2,
                ),
              )
            : Row(
                mainAxisSize: MainAxisSize.min,
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  if (icon != null) ...[
                    Icon(icon, size: 20),
                    const SizedBox(width: 8),
                  ],
                  Text(text, style: AppTypography.button),
                ],
              ),
      ),
    );
  }
}

// presentation/widgets/buttons/secondary_button.dart

class SecondaryButton extends StatelessWidget {
  final String text;
  final VoidCallback? onPressed;
  final bool isLoading;
  final IconData? icon;

  const SecondaryButton({
    super.key,
    required this.text,
    this.onPressed,
    this.isLoading = false,
    this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 52,
      child: OutlinedButton(
        onPressed: isLoading ? null : onPressed,
        style: OutlinedButton.styleFrom(
          foregroundColor: AppColors.primary,
          side: const BorderSide(color: AppColors.primary),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
          ),
        ),
        child: isLoading
            ? const SizedBox(
                width: 24,
                height: 24,
                child: CircularProgressIndicator(strokeWidth: 2),
              )
            : Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (icon != null) ...[
                    Icon(icon, size: 20),
                    const SizedBox(width: 8),
                  ],
                  Text(text, style: AppTypography.button),
                ],
              ),
      ),
    );
  }
}
```

### 5.2 Input Fields

```dart
// presentation/widgets/inputs/app_text_field.dart

class AppTextField extends StatelessWidget {
  final TextEditingController? controller;
  final String? label;
  final String? hint;
  final bool obscureText;
  final TextInputType? keyboardType;
  final IconData? prefixIcon;
  final Widget? suffixIcon;
  final String? Function(String?)? validator;
  final void Function(String)? onChanged;
  final int maxLines;
  final bool enabled;

  const AppTextField({
    super.key,
    this.controller,
    this.label,
    this.hint,
    this.obscureText = false,
    this.keyboardType,
    this.prefixIcon,
    this.suffixIcon,
    this.validator,
    this.onChanged,
    this.maxLines = 1,
    this.enabled = true,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (label != null) ...[
          Text(
            label!,
            style: AppTypography.labelLarge.copyWith(
              color: AppColors.textPrimary,
            ),
          ),
          const SizedBox(height: 8),
        ],
        TextFormField(
          controller: controller,
          obscureText: obscureText,
          keyboardType: keyboardType,
          validator: validator,
          onChanged: onChanged,
          maxLines: maxLines,
          enabled: enabled,
          style: AppTypography.bodyMedium,
          decoration: InputDecoration(
            hintText: hint,
            hintStyle: AppTypography.bodyMedium.copyWith(
              color: AppColors.textTertiary,
            ),
            prefixIcon: prefixIcon != null
                ? Icon(prefixIcon, color: AppColors.textSecondary)
                : null,
            suffixIcon: suffixIcon,
            filled: true,
            fillColor: enabled ? AppColors.surface : AppColors.border.withOpacity(0.3),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
              borderSide: const BorderSide(color: AppColors.border),
            ),
            enabledBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
              borderSide: const BorderSide(color: AppColors.border),
            ),
            focusedBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
              borderSide: const BorderSide(color: AppColors.primary, width: 2),
            ),
            errorBorder: OutlineInputBorder(
              borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
              borderSide: const BorderSide(color: AppColors.error),
            ),
            contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
          ),
        ),
      ],
    );
  }
}
```

### 5.3 Cards

```dart
// presentation/widgets/cards/app_card.dart

class AppCard extends StatelessWidget {
  final Widget child;
  final EdgeInsetsGeometry? padding;
  final VoidCallback? onTap;
  final Color? backgroundColor;

  const AppCard({
    super.key,
    required this.child,
    this.padding,
    this.onTap,
    this.backgroundColor,
  });

  @override
  Widget build(BuildContext context) {
    return Material(
      color: backgroundColor ?? AppColors.surface,
      borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
        child: Container(
          padding: padding ?? AppSpacing.cardPadding,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
            border: Border.all(color: AppColors.border),
          ),
          child: child,
        ),
      ),
    );
  }
}

// presentation/widgets/cards/gradient_card.dart

class GradientCard extends StatelessWidget {
  final Widget child;
  final Gradient gradient;
  final EdgeInsetsGeometry? padding;
  final VoidCallback? onTap;

  const GradientCard({
    super.key,
    required this.child,
    required this.gradient,
    this.padding,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Material(
      borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
        child: Container(
          padding: padding ?? AppSpacing.cardPadding,
          decoration: BoxDecoration(
            gradient: gradient,
            borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
          ),
          child: child,
        ),
      ),
    );
  }
}
```

### 5.4 Feedback Widgets

```dart
// presentation/widgets/feedback/loading_indicator.dart

class LoadingIndicator extends StatelessWidget {
  final String? message;
  final Color? color;

  const LoadingIndicator({super.key, this.message, this.color});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          CircularProgressIndicator(
            color: color ?? AppColors.primary,
          ),
          if (message != null) ...[
            const SizedBox(height: 16),
            Text(
              message!,
              style: AppTypography.bodyMedium.copyWith(
                color: AppColors.textSecondary,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

// presentation/widgets/feedback/empty_state.dart

class EmptyState extends StatelessWidget {
  final String title;
  final String? message;
  final IconData? icon;
  final String? actionLabel;
  final VoidCallback? onAction;

  const EmptyState({
    super.key,
    required this.title,
    this.message,
    this.icon,
    this.actionLabel,
    this.onAction,
  });

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (icon != null)
              Icon(
                icon,
                size: 64,
                color: AppColors.textTertiary,
              ),
            const SizedBox(height: 16),
            Text(
              title,
              style: AppTypography.headlineSmall,
              textAlign: TextAlign.center,
            ),
            if (message != null) ...[
              const SizedBox(height: 8),
              Text(
                message!,
                style: AppTypography.bodyMedium.copyWith(
                  color: AppColors.textSecondary,
                ),
                textAlign: TextAlign.center,
              ),
            ],
            if (actionLabel != null && onAction != null) ...[
              const SizedBox(height: 24),
              PrimaryButton(
                text: actionLabel!,
                onPressed: onAction,
                isFullWidth: false,
              ),
            ],
          ],
        ),
      ),
    );
  }
}

// presentation/widgets/feedback/error_view.dart

class ErrorView extends StatelessWidget {
  final String message;
  final VoidCallback? onRetry;

  const ErrorView({
    super.key,
    required this.message,
    this.onRetry,
  });

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(
              Icons.error_outline,
              size: 64,
              color: AppColors.error,
            ),
            const SizedBox(height: 16),
            Text(
              'Oops! Something went wrong',
              style: AppTypography.headlineSmall,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              message,
              style: AppTypography.bodyMedium.copyWith(
                color: AppColors.textSecondary,
              ),
              textAlign: TextAlign.center,
            ),
            if (onRetry != null) ...[
              const SizedBox(height: 24),
              PrimaryButton(
                text: 'Try Again',
                onPressed: onRetry,
                isFullWidth: false,
                icon: Icons.refresh,
              ),
            ],
          ],
        ),
      ),
    );
  }
}
```

---

## 6. Navigation Configuration

### 6.1 GoRouter Setup

```dart
// presentation/navigation/app_router.dart

final routerProvider = Provider<GoRouter>((ref) {
  final authState = ref.watch(authProvider);

  return GoRouter(
    initialLocation: AppRoutes.splash,
    debugLogDiagnostics: true,
    refreshListenable: GoRouterRefreshStream(ref.read(authProvider.notifier).stream),
    redirect: (context, state) {
      final isAuthenticated = authState.maybeWhen(
        authenticated: (_) => true,
        orElse: () => false,
      );

      final isAuthRoute = state.matchedLocation == AppRoutes.login ||
          state.matchedLocation == AppRoutes.register ||
          state.matchedLocation == AppRoutes.onboarding;

      final isSplash = state.matchedLocation == AppRoutes.splash;

      // Don't redirect on splash
      if (isSplash) return null;

      // Redirect to login if not authenticated
      if (!isAuthenticated && !isAuthRoute) {
        return AppRoutes.login;
      }

      // Redirect to home if authenticated and on auth route
      if (isAuthenticated && isAuthRoute) {
        return AppRoutes.home;
      }

      return null;
    },
    routes: [
      // Splash
      GoRoute(
        path: AppRoutes.splash,
        builder: (context, state) => const SplashScreen(),
      ),

      // Onboarding
      GoRoute(
        path: AppRoutes.onboarding,
        builder: (context, state) => const OnboardingScreen(),
      ),

      // Auth routes
      GoRoute(
        path: AppRoutes.login,
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: AppRoutes.register,
        builder: (context, state) => const RegisterScreen(),
      ),
      GoRoute(
        path: AppRoutes.forgotPassword,
        builder: (context, state) => const ForgotPasswordScreen(),
      ),
      GoRoute(
        path: AppRoutes.otpVerification,
        builder: (context, state) {
          final phone = state.extra as String?;
          return OTPVerificationScreen(phone: phone ?? '');
        },
      ),

      // Main app with bottom navigation
      ShellRoute(
        builder: (context, state, child) => MainShell(child: child),
        routes: [
          GoRoute(
            path: AppRoutes.home,
            pageBuilder: (context, state) => const NoTransitionPage(
              child: HomeScreen(),
            ),
          ),
          GoRoute(
            path: AppRoutes.topics,
            pageBuilder: (context, state) => const NoTransitionPage(
              child: TopicsScreen(),
            ),
            routes: [
              GoRoute(
                path: ':topicId/scenarios',
                builder: (context, state) {
                  final topicId = state.pathParameters['topicId']!;
                  return ScenarioSelectionScreen(topicId: topicId);
                },
              ),
            ],
          ),
          GoRoute(
            path: AppRoutes.progress,
            pageBuilder: (context, state) => const NoTransitionPage(
              child: ProgressScreen(),
            ),
            routes: [
              GoRoute(
                path: 'skill/:skillId',
                builder: (context, state) {
                  final skillId = state.pathParameters['skillId']!;
                  return SkillDetailScreen(skillId: skillId);
                },
              ),
            ],
          ),
          GoRoute(
            path: AppRoutes.achievements,
            pageBuilder: (context, state) => const NoTransitionPage(
              child: AchievementsScreen(),
            ),
          ),
          GoRoute(
            path: AppRoutes.profile,
            pageBuilder: (context, state) => const NoTransitionPage(
              child: ProfileScreen(),
            ),
          ),
        ],
      ),

      // Conversation flow
      GoRoute(
        path: '/conversation/:sessionId',
        builder: (context, state) {
          final sessionId = state.pathParameters['sessionId']!;
          return ConversationScreen(sessionId: sessionId);
        },
        routes: [
          GoRoute(
            path: 'summary',
            builder: (context, state) {
              final sessionId = state.pathParameters['sessionId']!;
              return ConversationSummaryScreen(sessionId: sessionId);
            },
          ),
        ],
      ),

      // History
      GoRoute(
        path: AppRoutes.conversationHistory,
        builder: (context, state) => const ConversationHistoryScreen(),
        routes: [
          GoRoute(
            path: ':conversationId',
            builder: (context, state) {
              final id = state.pathParameters['conversationId']!;
              return ConversationDetailScreen(conversationId: id);
            },
          ),
        ],
      ),

      // Settings
      GoRoute(
        path: AppRoutes.settings,
        builder: (context, state) => const SettingsScreen(),
        routes: [
          GoRoute(
            path: 'notifications',
            builder: (context, state) => const NotificationSettingsScreen(),
          ),
          GoRoute(
            path: 'learning',
            builder: (context, state) => const LearningPreferencesScreen(),
          ),
        ],
      ),

      // Subscription
      GoRoute(
        path: AppRoutes.subscription,
        builder: (context, state) => const SubscriptionScreen(),
      ),
      GoRoute(
        path: AppRoutes.payment,
        builder: (context, state) {
          final planId = state.extra as String?;
          return PaymentScreen(planId: planId);
        },
      ),

      // Leaderboard
      GoRoute(
        path: AppRoutes.leaderboard,
        builder: (context, state) => const LeaderboardScreen(),
      ),

      // Edit profile
      GoRoute(
        path: AppRoutes.editProfile,
        builder: (context, state) => const EditProfileScreen(),
      ),
    ],
    errorBuilder: (context, state) => Scaffold(
      body: Center(
        child: Text('Page not found: ${state.matchedLocation}'),
      ),
    ),
  );
});
```

### 6.2 Main Shell (Bottom Navigation)

```dart
// presentation/navigation/main_shell.dart

class MainShell extends ConsumerWidget {
  final Widget child;

  const MainShell({super.key, required this.child});

  static const _navItems = [
    _NavItem(icon: Icons.home_outlined, activeIcon: Icons.home, label: 'Home', route: AppRoutes.home),
    _NavItem(icon: Icons.topic_outlined, activeIcon: Icons.topic, label: 'Topics', route: AppRoutes.topics),
    _NavItem(icon: Icons.insights_outlined, activeIcon: Icons.insights, label: 'Progress', route: AppRoutes.progress),
    _NavItem(icon: Icons.emoji_events_outlined, activeIcon: Icons.emoji_events, label: 'Achievements', route: AppRoutes.achievements),
    _NavItem(icon: Icons.person_outline, activeIcon: Icons.person, label: 'Profile', route: AppRoutes.profile),
  ];

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final location = GoRouterState.of(context).matchedLocation;
    final currentIndex = _navItems.indexWhere((item) => location.startsWith(item.route));

    return Scaffold(
      body: child,
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          color: AppColors.surface,
          boxShadow: [AppShadows.medium],
        ),
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 8),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: _navItems.asMap().entries.map((entry) {
                final index = entry.key;
                final item = entry.value;
                final isSelected = index == currentIndex;

                return _NavBarItem(
                  icon: isSelected ? item.activeIcon : item.icon,
                  label: item.label,
                  isSelected: isSelected,
                  onTap: () => context.go(item.route),
                );
              }).toList(),
            ),
          ),
        ),
      ),
    );
  }
}

class _NavItem {
  final IconData icon;
  final IconData activeIcon;
  final String label;
  final String route;

  const _NavItem({
    required this.icon,
    required this.activeIcon,
    required this.label,
    required this.route,
  });
}

class _NavBarItem extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool isSelected;
  final VoidCallback onTap;

  const _NavBarItem({
    required this.icon,
    required this.label,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(12),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        decoration: BoxDecoration(
          color: isSelected ? AppColors.primary.withOpacity(0.1) : Colors.transparent,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              icon,
              color: isSelected ? AppColors.primary : AppColors.textSecondary,
              size: 24,
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: AppTypography.labelSmall.copyWith(
                color: isSelected ? AppColors.primary : AppColors.textSecondary,
                fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
```

---

## Summary

This document covers:

1. **25 Screens** organized by flow
2. **Authentication Flow** - Splash, Onboarding, Login, Register
3. **Main App Screens** - Home, Topics, Progress, Achievements, Profile
4. **Conversation Flow** - Topic selection, Conversation, Summary
5. **Shared Widgets** - Buttons, Inputs, Cards, Feedback
6. **Navigation** - GoRouter with auth guards and bottom navigation
