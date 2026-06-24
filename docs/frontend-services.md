# Flutter Frontend Services - Deep Dive

> **Document Version**: 1.0
> **Last Updated**: June 16, 2026

---

## Table of Contents

1. [API Service Layer](#1-api-service-layer)
2. [WebSocket Service](#2-websocket-service)
3. [Audio Service](#3-audio-service)
4. [Storage Service](#4-storage-service)
5. [Notification Service](#5-notification-service)
6. [Real-Time Conversation Flow](#6-real-time-conversation-flow)

---

## 1. API Service Layer

### 1.1 API Client Configuration

```dart
// services/api/api_client.dart

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

class ApiClient {
  late final Dio _dio;
  final Ref _ref;

  ApiClient(this._ref) {
    _dio = Dio(
      BaseOptions(
        baseUrl: AppConfig.apiBaseUrl,
        connectTimeout: const Duration(seconds: 30),
        receiveTimeout: const Duration(seconds: 30),
        sendTimeout: const Duration(seconds: 30),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ),
    );

    _dio.interceptors.addAll([
      AuthInterceptor(_ref),
      LoggingInterceptor(),
      RetryInterceptor(_dio),
      ErrorInterceptor(),
    ]);
  }

  Dio get dio => _dio;

  // Convenience methods
  Future<Response<T>> get<T>(
    String path, {
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) {
    return _dio.get<T>(path, queryParameters: queryParameters, options: options);
  }

  Future<Response<T>> post<T>(
    String path, {
    dynamic data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) {
    return _dio.post<T>(path, data: data, queryParameters: queryParameters, options: options);
  }

  Future<Response<T>> put<T>(
    String path, {
    dynamic data,
    Options? options,
  }) {
    return _dio.put<T>(path, data: data, options: options);
  }

  Future<Response<T>> patch<T>(
    String path, {
    dynamic data,
    Options? options,
  }) {
    return _dio.patch<T>(path, data: data, options: options);
  }

  Future<Response<T>> delete<T>(
    String path, {
    dynamic data,
    Options? options,
  }) {
    return _dio.delete<T>(path, data: data, options: options);
  }
}
```

### 1.2 API Interceptors

```dart
// services/api/api_interceptors.dart

// Auth Interceptor - Adds JWT token to requests
class AuthInterceptor extends Interceptor {
  final Ref _ref;

  AuthInterceptor(this._ref);

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) async {
    // Skip auth for public endpoints
    if (_isPublicEndpoint(options.path)) {
      return handler.next(options);
    }

    final token = await _ref.read(secureStorageProvider).getAccessToken();
    if (token != null) {
      options.headers['Authorization'] = 'Bearer $token';
    }

    handler.next(options);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) async {
    if (err.response?.statusCode == 401) {
      // Try to refresh token
      final refreshed = await _tryRefreshToken();
      if (refreshed) {
        // Retry the request
        final retryResponse = await _retry(err.requestOptions);
        return handler.resolve(retryResponse);
      } else {
        // Logout user
        _ref.read(authProvider.notifier).logout();
      }
    }
    handler.next(err);
  }

  Future<bool> _tryRefreshToken() async {
    try {
      final refreshToken = await _ref.read(secureStorageProvider).getRefreshToken();
      if (refreshToken == null) return false;

      final response = await Dio().post(
        '${AppConfig.apiBaseUrl}/auth/refresh',
        data: {'refresh_token': refreshToken},
      );

      final newAccessToken = response.data['access_token'];
      final newRefreshToken = response.data['refresh_token'];

      await _ref.read(secureStorageProvider).saveTokens(
        accessToken: newAccessToken,
        refreshToken: newRefreshToken,
      );

      return true;
    } catch (e) {
      return false;
    }
  }

  bool _isPublicEndpoint(String path) {
    const publicEndpoints = [
      '/auth/login',
      '/auth/register',
      '/auth/refresh',
      '/auth/otp/send',
      '/auth/otp/verify',
      '/auth/password/forgot',
    ];
    return publicEndpoints.any((endpoint) => path.contains(endpoint));
  }
}

// Logging Interceptor
class LoggingInterceptor extends Interceptor {
  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    Logger.d('API Request: ${options.method} ${options.path}');
    Logger.d('Headers: ${options.headers}');
    if (options.data != null) {
      Logger.d('Body: ${options.data}');
    }
    handler.next(options);
  }

  @override
  void onResponse(Response response, ResponseInterceptorHandler handler) {
    Logger.d('API Response: ${response.statusCode} ${response.requestOptions.path}');
    handler.next(response);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    Logger.e('API Error: ${err.message}', error: err);
    handler.next(err);
  }
}

// Retry Interceptor
class RetryInterceptor extends Interceptor {
  final Dio _dio;
  final int maxRetries;

  RetryInterceptor(this._dio, {this.maxRetries = 3});

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) async {
    final retryCount = err.requestOptions.extra['retryCount'] ?? 0;

    if (_shouldRetry(err) && retryCount < maxRetries) {
      await Future.delayed(Duration(seconds: retryCount + 1));

      err.requestOptions.extra['retryCount'] = retryCount + 1;

      try {
        final response = await _dio.fetch(err.requestOptions);
        return handler.resolve(response);
      } catch (e) {
        return handler.next(err);
      }
    }

    handler.next(err);
  }

  bool _shouldRetry(DioException err) {
    return err.type == DioExceptionType.connectionTimeout ||
           err.type == DioExceptionType.receiveTimeout ||
           (err.response?.statusCode ?? 0) >= 500;
  }
}

// Error Interceptor - Convert to app exceptions
class ErrorInterceptor extends Interceptor {
  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    final exception = _mapToAppException(err);
    handler.reject(
      DioException(
        requestOptions: err.requestOptions,
        error: exception,
        response: err.response,
        type: err.type,
      ),
    );
  }

  AppException _mapToAppException(DioException err) {
    switch (err.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.sendTimeout:
        return const NetworkException('Connection timeout');
      case DioExceptionType.connectionError:
        return const NetworkException('No internet connection');
      case DioExceptionType.badResponse:
        return _handleBadResponse(err.response);
      default:
        return const UnknownException('Something went wrong');
    }
  }

  AppException _handleBadResponse(Response? response) {
    final statusCode = response?.statusCode ?? 0;
    final data = response?.data;
    final message = data?['error']?['message'] ?? 'Unknown error';

    switch (statusCode) {
      case 400:
        return ValidationException(message);
      case 401:
        return const UnauthorizedException('Session expired');
      case 403:
        return ForbiddenException(message);
      case 404:
        return NotFoundException(message);
      case 429:
        return const RateLimitException('Too many requests');
      default:
        return ServerException(message);
    }
  }
}
```

### 1.3 API Service Example (Retrofit)

```dart
// services/api/conversation_api_service.dart

import 'package:retrofit/retrofit.dart';
import 'package:dio/dio.dart';

part 'conversation_api_service.g.dart';

@RestApi()
abstract class ConversationApiService {
  factory ConversationApiService(Dio dio, {String baseUrl}) = _ConversationApiService;

  @POST('/conversations')
  Future<ConversationResponse> createConversation(
    @Body() CreateConversationRequest request,
  );

  @GET('/conversations')
  Future<PaginatedResponse<ConversationModel>> getConversations({
    @Query('page') int page = 1,
    @Query('limit') int limit = 20,
    @Query('status') String? status,
  });

  @GET('/conversations/{id}')
  Future<ConversationDetailResponse> getConversation(
    @Path('id') String id,
  );

  @GET('/conversations/{id}/transcript')
  Future<TranscriptResponse> getTranscript(
    @Path('id') String id,
  );

  @GET('/conversations/{id}/feedback')
  Future<FeedbackResponse> getFeedback(
    @Path('id') String id,
  );

  @POST('/conversations/{id}/end')
  Future<ConversationSummaryResponse> endConversation(
    @Path('id') String id,
  );

  @DELETE('/conversations/{id}')
  Future<void> deleteConversation(
    @Path('id') String id,
  );

  @PATCH('/conversations/{id}')
  Future<ConversationModel> updateConversation(
    @Path('id') String id,
    @Body() UpdateConversationRequest request,
  );
}

// Request/Response models
@freezed
class CreateConversationRequest with _$CreateConversationRequest {
  const factory CreateConversationRequest({
    required String conversationType,
    String? topicId,
    String? scenarioId,
  }) = _CreateConversationRequest;

  factory CreateConversationRequest.fromJson(Map<String, dynamic> json) =>
      _$CreateConversationRequestFromJson(json);
}

@freezed
class ConversationResponse with _$ConversationResponse {
  const factory ConversationResponse({
    required String id,
    required String sessionId,
    required String wsUrl,
    required String status,
    ConversationModel? conversation,
  }) = _ConversationResponse;

  factory ConversationResponse.fromJson(Map<String, dynamic> json) =>
      _$ConversationResponseFromJson(json);
}
```

---

## 2. WebSocket Service

### 2.1 WebSocket Client

```dart
// services/websocket/websocket_client.dart

import 'dart:async';
import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';

enum WebSocketStatus { disconnected, connecting, connected, reconnecting }

class WebSocketClient {
  WebSocketChannel? _channel;
  final _statusController = StreamController<WebSocketStatus>.broadcast();
  final _messageController = StreamController<Map<String, dynamic>>.broadcast();

  Timer? _heartbeatTimer;
  Timer? _reconnectTimer;
  int _reconnectAttempts = 0;
  static const _maxReconnectAttempts = 5;

  String? _currentUrl;
  Map<String, String>? _currentHeaders;

  WebSocketStatus _status = WebSocketStatus.disconnected;
  WebSocketStatus get status => _status;

  Stream<WebSocketStatus> get statusStream => _statusController.stream;
  Stream<Map<String, dynamic>> get messageStream => _messageController.stream;

  Future<void> connect(String url, {Map<String, String>? headers}) async {
    _currentUrl = url;
    _currentHeaders = headers;
    _setStatus(WebSocketStatus.connecting);

    try {
      _channel = WebSocketChannel.connect(
        Uri.parse(url),
        protocols: headers != null ? null : ['json'],
      );

      await _channel!.ready;
      _setStatus(WebSocketStatus.connected);
      _reconnectAttempts = 0;
      _startHeartbeat();

      _channel!.stream.listen(
        _onMessage,
        onError: _onError,
        onDone: _onDone,
        cancelOnError: false,
      );
    } catch (e) {
      Logger.e('WebSocket connection failed', error: e);
      _setStatus(WebSocketStatus.disconnected);
      _scheduleReconnect();
    }
  }

  void _onMessage(dynamic message) {
    try {
      final data = jsonDecode(message as String) as Map<String, dynamic>;

      // Handle pong (heartbeat response)
      if (data['type'] == 'pong') {
        return;
      }

      _messageController.add(data);
    } catch (e) {
      Logger.e('Failed to parse WebSocket message', error: e);
    }
  }

  void _onError(dynamic error) {
    Logger.e('WebSocket error', error: error);
    _setStatus(WebSocketStatus.disconnected);
    _scheduleReconnect();
  }

  void _onDone() {
    Logger.d('WebSocket connection closed');
    _setStatus(WebSocketStatus.disconnected);
    _stopHeartbeat();
    _scheduleReconnect();
  }

  void send(Map<String, dynamic> message) {
    if (_status != WebSocketStatus.connected) {
      Logger.w('Cannot send message: WebSocket not connected');
      return;
    }

    try {
      _channel?.sink.add(jsonEncode(message));
    } catch (e) {
      Logger.e('Failed to send WebSocket message', error: e);
    }
  }

  void sendAudio(List<int> audioData, int sequence) {
    send({
      'type': 'audio',
      'data': base64Encode(audioData),
      'sequence': sequence,
      'timestamp': DateTime.now().toIso8601String(),
    });
  }

  void sendText(String text) {
    send({
      'type': 'text',
      'text': text,
      'timestamp': DateTime.now().toIso8601String(),
    });
  }

  void sendEnd() {
    send({
      'type': 'end',
      'timestamp': DateTime.now().toIso8601String(),
    });
  }

  void _startHeartbeat() {
    _heartbeatTimer?.cancel();
    _heartbeatTimer = Timer.periodic(const Duration(seconds: 30), (_) {
      send({'type': 'ping'});
    });
  }

  void _stopHeartbeat() {
    _heartbeatTimer?.cancel();
    _heartbeatTimer = null;
  }

  void _scheduleReconnect() {
    if (_reconnectAttempts >= _maxReconnectAttempts) {
      Logger.e('Max reconnect attempts reached');
      return;
    }

    _reconnectTimer?.cancel();
    final delay = Duration(seconds: (1 << _reconnectAttempts).clamp(1, 30));

    _setStatus(WebSocketStatus.reconnecting);
    _reconnectAttempts++;

    Logger.d('Scheduling reconnect in ${delay.inSeconds}s (attempt $_reconnectAttempts)');

    _reconnectTimer = Timer(delay, () {
      if (_currentUrl != null) {
        connect(_currentUrl!, headers: _currentHeaders);
      }
    });
  }

  void _setStatus(WebSocketStatus newStatus) {
    if (_status != newStatus) {
      _status = newStatus;
      _statusController.add(newStatus);
    }
  }

  Future<void> disconnect() async {
    _reconnectTimer?.cancel();
    _stopHeartbeat();
    await _channel?.sink.close();
    _channel = null;
    _setStatus(WebSocketStatus.disconnected);
    _currentUrl = null;
    _currentHeaders = null;
    _reconnectAttempts = 0;
  }

  void dispose() {
    disconnect();
    _statusController.close();
    _messageController.close();
  }
}
```

### 2.2 Conversation WebSocket Handler

```dart
// services/websocket/conversation_socket.dart

class ConversationSocket {
  final WebSocketClient _client;
  final String sessionId;
  final String token;

  final _transcriptController = StreamController<TranscriptEvent>.broadcast();
  final _responseController = StreamController<AIResponseEvent>.broadcast();
  final _feedbackController = StreamController<FeedbackEvent>.broadcast();
  final _errorController = StreamController<ErrorEvent>.broadcast();

  StreamSubscription? _messageSubscription;

  Stream<TranscriptEvent> get transcriptStream => _transcriptController.stream;
  Stream<AIResponseEvent> get responseStream => _responseController.stream;
  Stream<FeedbackEvent> get feedbackStream => _feedbackController.stream;
  Stream<ErrorEvent> get errorStream => _errorController.stream;
  Stream<WebSocketStatus> get statusStream => _client.statusStream;

  ConversationSocket({
    required WebSocketClient client,
    required this.sessionId,
    required this.token,
  }) : _client = client;

  Future<void> connect() async {
    final url = '${AppConfig.wsBaseUrl}/conversation/$sessionId?token=$token';
    await _client.connect(url);
    _listenToMessages();
  }

  void _listenToMessages() {
    _messageSubscription = _client.messageStream.listen((message) {
      final type = message['type'] as String?;

      switch (type) {
        case 'connected':
          Logger.d('Conversation socket connected');
          break;

        case 'transcript':
          _transcriptController.add(TranscriptEvent.fromJson(message));
          break;

        case 'response':
          _responseController.add(AIResponseEvent.fromJson(message));
          break;

        case 'feedback':
          _feedbackController.add(FeedbackEvent.fromJson(message));
          break;

        case 'summary':
          // Handle end of conversation summary
          _responseController.add(AIResponseEvent.summary(message));
          break;

        case 'error':
          _errorController.add(ErrorEvent.fromJson(message));
          break;

        default:
          Logger.w('Unknown WebSocket message type: $type');
      }
    });
  }

  void sendAudio(List<int> audioData, int sequence) {
    _client.sendAudio(audioData, sequence);
  }

  void endConversation() {
    _client.sendEnd();
  }

  Future<void> disconnect() async {
    await _messageSubscription?.cancel();
    await _client.disconnect();
  }

  void dispose() {
    disconnect();
    _transcriptController.close();
    _responseController.close();
    _feedbackController.close();
    _errorController.close();
  }
}

// Event classes
@freezed
class TranscriptEvent with _$TranscriptEvent {
  const factory TranscriptEvent({
    required String text,
    required bool isFinal,
    required double confidence,
  }) = _TranscriptEvent;

  factory TranscriptEvent.fromJson(Map<String, dynamic> json) =>
      _$TranscriptEventFromJson(json);
}

@freezed
class AIResponseEvent with _$AIResponseEvent {
  const factory AIResponseEvent({
    required String text,
    String? audioBase64,
    required int sequence,
    bool? isComplete,
  }) = _AIResponseEvent;

  const factory AIResponseEvent.summary(Map<String, dynamic> data) = _SummaryEvent;

  factory AIResponseEvent.fromJson(Map<String, dynamic> json) =>
      _$AIResponseEventFromJson(json);
}

@freezed
class FeedbackEvent with _$FeedbackEvent {
  const factory FeedbackEvent({
    PronunciationFeedback? pronunciation,
    GrammarFeedback? grammar,
    List<String>? suggestions,
  }) = _FeedbackEvent;

  factory FeedbackEvent.fromJson(Map<String, dynamic> json) =>
      _$FeedbackEventFromJson(json);
}
```

---

## 3. Audio Service

### 3.1 Main Audio Service

```dart
// services/audio/audio_service.dart

class AudioService {
  final AudioRecorder _recorder;
  final AudioPlayer _player;
  final AudioProcessor _processor;

  final _recordingStateController = StreamController<RecordingState>.broadcast();
  final _playbackStateController = StreamController<PlaybackState>.broadcast();
  final _audioLevelController = StreamController<double>.broadcast();

  Stream<RecordingState> get recordingState => _recordingStateController.stream;
  Stream<PlaybackState> get playbackState => _playbackStateController.stream;
  Stream<double> get audioLevel => _audioLevelController.stream;

  bool _isInitialized = false;

  AudioService({
    AudioRecorder? recorder,
    AudioPlayer? player,
    AudioProcessor? processor,
  })  : _recorder = recorder ?? AudioRecorder(),
        _player = player ?? AudioPlayer(),
        _processor = processor ?? AudioProcessor();

  Future<void> initialize() async {
    if (_isInitialized) return;

    await _recorder.initialize();
    await _player.initialize();
    _isInitialized = true;

    // Forward streams
    _recorder.stateStream.listen(_recordingStateController.add);
    _recorder.levelStream.listen(_audioLevelController.add);
    _player.stateStream.listen(_playbackStateController.add);
  }

  Future<bool> requestPermissions() async {
    final status = await Permission.microphone.request();
    return status.isGranted;
  }

  Future<bool> hasPermissions() async {
    return await Permission.microphone.isGranted;
  }

  // Recording methods
  Future<void> startRecording({
    required void Function(List<int> chunk, int sequence) onAudioChunk,
  }) async {
    await _recorder.start(
      onChunk: (rawChunk) {
        // Process and compress audio
        final processedChunk = _processor.processChunk(rawChunk);
        onAudioChunk(processedChunk, _recorder.currentSequence);
      },
    );
  }

  Future<void> stopRecording() async {
    await _recorder.stop();
  }

  Future<void> pauseRecording() async {
    await _recorder.pause();
  }

  Future<void> resumeRecording() async {
    await _recorder.resume();
  }

  // Playback methods
  Future<void> playAudio(String base64Audio) async {
    final audioBytes = base64Decode(base64Audio);
    await _player.playBytes(audioBytes);
  }

  Future<void> playUrl(String url) async {
    await _player.playUrl(url);
  }

  Future<void> stopPlayback() async {
    await _player.stop();
  }

  Future<void> pausePlayback() async {
    await _player.pause();
  }

  Future<void> resumePlayback() async {
    await _player.resume();
  }

  void setPlaybackSpeed(double speed) {
    _player.setSpeed(speed);
  }

  void dispose() {
    _recorder.dispose();
    _player.dispose();
    _recordingStateController.close();
    _playbackStateController.close();
    _audioLevelController.close();
  }
}

enum RecordingState { idle, recording, paused, error }
enum PlaybackState { idle, playing, paused, completed, error }
```

### 3.2 Audio Recorder

```dart
// services/audio/audio_recorder.dart

class AudioRecorder {
  FlutterSoundRecorder? _recorder;
  StreamController<RecordingState>? _stateController;
  StreamController<double>? _levelController;
  StreamSubscription? _recorderSubscription;

  int _sequence = 0;
  int get currentSequence => _sequence;

  static const _sampleRate = 16000;
  static const _numChannels = 1;
  static const _chunkDurationMs = 100; // 100ms chunks

  Stream<RecordingState> get stateStream =>
      _stateController?.stream ?? const Stream.empty();
  Stream<double> get levelStream =>
      _levelController?.stream ?? const Stream.empty();

  Future<void> initialize() async {
    _recorder = FlutterSoundRecorder();
    _stateController = StreamController<RecordingState>.broadcast();
    _levelController = StreamController<double>.broadcast();

    await _recorder!.openRecorder();
    await _recorder!.setSubscriptionDuration(
      const Duration(milliseconds: 50),
    );
  }

  Future<void> start({
    required void Function(List<int> chunk) onChunk,
  }) async {
    if (_recorder == null) {
      throw StateError('AudioRecorder not initialized');
    }

    _sequence = 0;
    _stateController?.add(RecordingState.recording);

    // Configure audio session
    final session = await AudioSession.instance;
    await session.configure(const AudioSessionConfiguration(
      avAudioSessionCategory: AVAudioSessionCategory.playAndRecord,
      avAudioSessionMode: AVAudioSessionMode.spokenAudio,
      avAudioSessionRouteSharingPolicy: AVAudioSessionRouteSharingPolicy.defaultPolicy,
      avAudioSessionSetActiveOptions: AVAudioSessionSetActiveOptions.none,
      androidAudioAttributes: AndroidAudioAttributes(
        contentType: AndroidAudioContentType.speech,
        flags: AndroidAudioFlags.none,
        usage: AndroidAudioUsage.voiceCommunication,
      ),
      androidAudioFocusGainType: AndroidAudioFocusGainType.gain,
    ));

    // Start recording to stream
    final stream = await _recorder!.startRecorder(
      toStream: true,
      codec: Codec.pcm16,
      sampleRate: _sampleRate,
      numChannels: _numChannels,
    );

    // Collect chunks
    List<int> buffer = [];
    final samplesPerChunk = (_sampleRate * _chunkDurationMs) ~/ 1000;
    final bytesPerChunk = samplesPerChunk * 2; // 16-bit = 2 bytes

    _recorderSubscription = stream?.listen((data) {
      if (data is FoodData && data.data != null) {
        buffer.addAll(data.data!);

        // Send chunks when buffer is full
        while (buffer.length >= bytesPerChunk) {
          final chunk = buffer.sublist(0, bytesPerChunk);
          buffer = buffer.sublist(bytesPerChunk);
          _sequence++;
          onChunk(chunk);
        }
      }
    });

    // Monitor audio levels
    _recorder!.onProgress?.listen((event) {
      final level = event.decibels ?? -60;
      final normalizedLevel = ((level + 60) / 60).clamp(0.0, 1.0);
      _levelController?.add(normalizedLevel);
    });
  }

  Future<void> stop() async {
    await _recorderSubscription?.cancel();
    await _recorder?.stopRecorder();
    _stateController?.add(RecordingState.idle);
  }

  Future<void> pause() async {
    await _recorder?.pauseRecorder();
    _stateController?.add(RecordingState.paused);
  }

  Future<void> resume() async {
    await _recorder?.resumeRecorder();
    _stateController?.add(RecordingState.recording);
  }

  void dispose() {
    _recorderSubscription?.cancel();
    _recorder?.closeRecorder();
    _stateController?.close();
    _levelController?.close();
  }
}
```

### 3.3 Audio Player

```dart
// services/audio/audio_player.dart

class AudioPlayer {
  just_audio.AudioPlayer? _player;
  StreamController<PlaybackState>? _stateController;

  Stream<PlaybackState> get stateStream =>
      _stateController?.stream ?? const Stream.empty();

  Future<void> initialize() async {
    _player = just_audio.AudioPlayer();
    _stateController = StreamController<PlaybackState>.broadcast();

    // Listen to player state
    _player!.playerStateStream.listen((state) {
      if (state.processingState == just_audio.ProcessingState.completed) {
        _stateController?.add(PlaybackState.completed);
      } else if (state.playing) {
        _stateController?.add(PlaybackState.playing);
      } else {
        _stateController?.add(PlaybackState.paused);
      }
    });
  }

  Future<void> playBytes(List<int> audioBytes) async {
    final tempDir = await getTemporaryDirectory();
    final tempFile = File('${tempDir.path}/temp_audio_${DateTime.now().millisecondsSinceEpoch}.opus');
    await tempFile.writeAsBytes(audioBytes);

    await _player?.setFilePath(tempFile.path);
    await _player?.play();

    // Clean up temp file after playback
    _player?.playerStateStream.firstWhere(
      (state) => state.processingState == just_audio.ProcessingState.completed,
    ).then((_) => tempFile.delete());
  }

  Future<void> playUrl(String url) async {
    await _player?.setUrl(url);
    await _player?.play();
  }

  Future<void> stop() async {
    await _player?.stop();
    _stateController?.add(PlaybackState.idle);
  }

  Future<void> pause() async {
    await _player?.pause();
  }

  Future<void> resume() async {
    await _player?.play();
  }

  void setSpeed(double speed) {
    _player?.setSpeed(speed);
  }

  Duration? get duration => _player?.duration;
  Duration? get position => _player?.position;

  Stream<Duration> get positionStream =>
      _player?.positionStream ?? const Stream.empty();

  void dispose() {
    _player?.dispose();
    _stateController?.close();
  }
}
```

### 3.4 Audio Processor

```dart
// services/audio/audio_processor.dart

class AudioProcessor {
  // Voice Activity Detection threshold
  static const _vadThreshold = 0.02;

  // Process raw PCM audio chunk
  List<int> processChunk(List<int> rawChunk) {
    // 1. Apply noise suppression (simple high-pass filter)
    final filtered = _applyHighPassFilter(rawChunk);

    // 2. Check for voice activity
    if (!_hasVoiceActivity(filtered)) {
      return []; // Don't send silence
    }

    // 3. Encode to Opus for compression
    final encoded = _encodeToOpus(filtered);

    return encoded;
  }

  List<int> _applyHighPassFilter(List<int> samples) {
    // Simple first-order high-pass filter to remove DC offset
    // and low-frequency noise
    const alpha = 0.95;
    List<int> output = List.filled(samples.length, 0);
    double lastInput = 0;
    double lastOutput = 0;

    for (int i = 0; i < samples.length; i++) {
      final input = samples[i].toDouble();
      lastOutput = alpha * (lastOutput + input - lastInput);
      lastInput = input;
      output[i] = lastOutput.round();
    }

    return output;
  }

  bool _hasVoiceActivity(List<int> samples) {
    // Calculate RMS energy
    double sum = 0;
    for (final sample in samples) {
      sum += sample * sample;
    }
    final rms = sqrt(sum / samples.length) / 32768; // Normalize

    return rms > _vadThreshold;
  }

  List<int> _encodeToOpus(List<int> pcmSamples) {
    // Use opus_flutter for actual encoding
    // This is a simplified placeholder
    // In production, use proper Opus encoder

    // For now, just return the raw PCM
    // The server can handle PCM directly
    return pcmSamples;
  }
}
```

---

## 4. Storage Service

### 4.1 Secure Storage (Tokens)

```dart
// services/storage/secure_storage_service.dart

class SecureStorageService {
  final FlutterSecureStorage _storage;

  static const _accessTokenKey = 'access_token';
  static const _refreshTokenKey = 'refresh_token';
  static const _userIdKey = 'user_id';

  SecureStorageService() : _storage = const FlutterSecureStorage(
    aOptions: AndroidOptions(
      encryptedSharedPreferences: true,
    ),
    iOptions: IOSOptions(
      accessibility: KeychainAccessibility.first_unlock_this_device,
    ),
  );

  Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await Future.wait([
      _storage.write(key: _accessTokenKey, value: accessToken),
      _storage.write(key: _refreshTokenKey, value: refreshToken),
    ]);
  }

  Future<String?> getAccessToken() async {
    return _storage.read(key: _accessTokenKey);
  }

  Future<String?> getRefreshToken() async {
    return _storage.read(key: _refreshTokenKey);
  }

  Future<void> saveUserId(String userId) async {
    await _storage.write(key: _userIdKey, value: userId);
  }

  Future<String?> getUserId() async {
    return _storage.read(key: _userIdKey);
  }

  Future<void> clearAll() async {
    await _storage.deleteAll();
  }

  Future<bool> hasTokens() async {
    final token = await getAccessToken();
    return token != null && token.isNotEmpty;
  }
}
```

### 4.2 Local Storage (Hive)

```dart
// services/storage/local_storage_service.dart

class LocalStorageService {
  static const _userBox = 'user_box';
  static const _settingsBox = 'settings_box';
  static const _cacheBox = 'cache_box';
  static const _conversationBox = 'conversation_box';

  Future<void> initialize() async {
    await Hive.initFlutter();

    // Register adapters
    Hive.registerAdapter(UserModelAdapter());
    Hive.registerAdapter(UserPreferencesModelAdapter());
    Hive.registerAdapter(ConversationModelAdapter());

    // Open boxes
    await Future.wait([
      Hive.openBox(_userBox),
      Hive.openBox(_settingsBox),
      Hive.openBox(_cacheBox),
      Hive.openBox<ConversationModel>(_conversationBox),
    ]);
  }

  // User data
  Future<void> saveUser(UserModel user) async {
    final box = Hive.box(_userBox);
    await box.put('current_user', user.toJson());
  }

  UserModel? getUser() {
    final box = Hive.box(_userBox);
    final json = box.get('current_user');
    if (json != null) {
      return UserModel.fromJson(Map<String, dynamic>.from(json));
    }
    return null;
  }

  // Settings
  Future<void> saveSetting(String key, dynamic value) async {
    final box = Hive.box(_settingsBox);
    await box.put(key, value);
  }

  T? getSetting<T>(String key, {T? defaultValue}) {
    final box = Hive.box(_settingsBox);
    return box.get(key, defaultValue: defaultValue) as T?;
  }

  // Cache with expiration
  Future<void> cacheData(String key, dynamic data, {Duration? expiration}) async {
    final box = Hive.box(_cacheBox);
    final cacheEntry = {
      'data': data,
      'timestamp': DateTime.now().toIso8601String(),
      'expiration': expiration?.inMilliseconds,
    };
    await box.put(key, cacheEntry);
  }

  T? getCachedData<T>(String key) {
    final box = Hive.box(_cacheBox);
    final entry = box.get(key);

    if (entry == null) return null;

    final timestamp = DateTime.parse(entry['timestamp']);
    final expirationMs = entry['expiration'] as int?;

    if (expirationMs != null) {
      final expiration = Duration(milliseconds: expirationMs);
      if (DateTime.now().isAfter(timestamp.add(expiration))) {
        box.delete(key); // Clear expired cache
        return null;
      }
    }

    return entry['data'] as T?;
  }

  // Conversations (offline support)
  Future<void> saveConversation(ConversationModel conversation) async {
    final box = Hive.box<ConversationModel>(_conversationBox);
    await box.put(conversation.id, conversation);
  }

  List<ConversationModel> getOfflineConversations() {
    final box = Hive.box<ConversationModel>(_conversationBox);
    return box.values.toList();
  }

  // Clear all data
  Future<void> clearAll() async {
    await Future.wait([
      Hive.box(_userBox).clear(),
      Hive.box(_settingsBox).clear(),
      Hive.box(_cacheBox).clear(),
      Hive.box<ConversationModel>(_conversationBox).clear(),
    ]);
  }
}
```

---

## 5. Notification Service

```dart
// services/notification/push_notification_service.dart

class PushNotificationService {
  final FirebaseMessaging _messaging;
  final LocalNotificationService _localNotifications;

  final _tokenController = StreamController<String>.broadcast();
  final _messageController = StreamController<RemoteMessage>.broadcast();

  Stream<String> get tokenStream => _tokenController.stream;
  Stream<RemoteMessage> get messageStream => _messageController.stream;

  PushNotificationService({
    FirebaseMessaging? messaging,
    LocalNotificationService? localNotifications,
  })  : _messaging = messaging ?? FirebaseMessaging.instance,
        _localNotifications = localNotifications ?? LocalNotificationService();

  Future<void> initialize() async {
    // Request permission
    final settings = await _messaging.requestPermission(
      alert: true,
      badge: true,
      sound: true,
    );

    if (settings.authorizationStatus == AuthorizationStatus.authorized) {
      await _setupMessageHandlers();
      await _getToken();
    }
  }

  Future<void> _setupMessageHandlers() async {
    // Foreground messages
    FirebaseMessaging.onMessage.listen((message) {
      Logger.d('Received foreground message: ${message.messageId}');
      _messageController.add(message);
      _showLocalNotification(message);
    });

    // Background message tap
    FirebaseMessaging.onMessageOpenedApp.listen((message) {
      Logger.d('Message opened app: ${message.messageId}');
      _handleMessageTap(message);
    });

    // Check for initial message (app opened from terminated state)
    final initialMessage = await _messaging.getInitialMessage();
    if (initialMessage != null) {
      _handleMessageTap(initialMessage);
    }
  }

  Future<void> _getToken() async {
    final token = await _messaging.getToken();
    if (token != null) {
      Logger.d('FCM Token: $token');
      _tokenController.add(token);
    }

    // Listen for token refresh
    _messaging.onTokenRefresh.listen((token) {
      Logger.d('FCM Token refreshed: $token');
      _tokenController.add(token);
    });
  }

  void _showLocalNotification(RemoteMessage message) {
    _localNotifications.show(
      title: message.notification?.title ?? '',
      body: message.notification?.body ?? '',
      payload: jsonEncode(message.data),
    );
  }

  void _handleMessageTap(RemoteMessage message) {
    final data = message.data;
    final type = data['type'];
    final targetId = data['target_id'];

    // Navigate based on notification type
    switch (type) {
      case 'achievement':
        // Navigate to achievements
        break;
      case 'streak_reminder':
        // Navigate to home
        break;
      case 'conversation_summary':
        // Navigate to conversation detail
        break;
    }
  }

  Future<void> subscribeToTopic(String topic) async {
    await _messaging.subscribeToTopic(topic);
  }

  Future<void> unsubscribeFromTopic(String topic) async {
    await _messaging.unsubscribeFromTopic(topic);
  }

  void dispose() {
    _tokenController.close();
    _messageController.close();
  }
}
```

---

## 6. Real-Time Conversation Flow

### 6.1 Complete Conversation Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                      REAL-TIME CONVERSATION FLOW                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐                                           ┌─────────────────┐
│   Flutter App   │                                           │    Backend      │
└────────┬────────┘                                           └────────┬────────┘
         │                                                              │
         │  1. POST /api/v1/conversations                               │
         │  {type: "scenario", scenarioId: "..."}                       │
         │─────────────────────────────────────────────────────────────>│
         │                                                              │
         │  Response: {sessionId, wsUrl}                                │
         │<─────────────────────────────────────────────────────────────│
         │                                                              │
         │  2. WebSocket Connect                                        │
         │  ws://api/ws/v1/conversation/{sessionId}?token=JWT           │
         │═════════════════════════════════════════════════════════════>│
         │                                                              │
         │  {type: "connected", sessionId: "..."}                       │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
         │  3. AI Initial Message                                       │
         │  {type: "response", text: "Hello! ...", audio: base64}       │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
    ┌────┴────┐                                                         │
    │ Play AI │                                                         │
    │  Audio  │                                                         │
    └────┬────┘                                                         │
         │                                                              │
    ┌────┴────┐                                                         │
    │  User   │                                                         │
    │ Speaks  │                                                         │
    └────┬────┘                                                         │
         │                                                              │
         │  4. Stream Audio Chunks (every 100ms)                        │
         │  {type: "audio", data: base64, sequence: 1}                  │
         │═════════════════════════════════════════════════════════════>│
         │  {type: "audio", data: base64, sequence: 2}                  │
         │═════════════════════════════════════════════════════════════>│
         │  {type: "audio", data: base64, sequence: 3}                  │
         │═════════════════════════════════════════════════════════════>│
         │                                                              │
         │  5. Partial Transcripts (streaming)                          │
         │  {type: "transcript", text: "I", isFinal: false}            │
         │<═════════════════════════════════════════════════════════════│
         │  {type: "transcript", text: "I think", isFinal: false}      │
         │<═════════════════════════════════════════════════════════════│
         │  {type: "transcript", text: "I think that", isFinal: true}  │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
    ┌────┴────┐                                                         │
    │  Show   │                                                         │
    │Transcript                                                         │
    └────┬────┘                                                         │
         │                                                              │
         │  6. AI Response (streaming)                                  │
         │  {type: "response", text: "That's", sequence: 1}            │
         │<═════════════════════════════════════════════════════════════│
         │  {type: "response", text: "That's interesting!", audio: ...} │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
         │  7. Feedback (async, non-blocking)                           │
         │  {type: "feedback", pronunciation: {...}, grammar: {...}}   │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
    ┌────┴────┐                                                         │
    │  Show   │                                                         │
    │Feedback │                                                         │
    └────┬────┘                                                         │
         │                                                              │
         │  ... Conversation continues ...                              │
         │                                                              │
         │  8. End Conversation                                         │
         │  {type: "end"}                                               │
         │═════════════════════════════════════════════════════════════>│
         │                                                              │
         │  9. Session Summary                                          │
         │  {type: "summary", report: {...}}                           │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
         │  10. WebSocket Close                                         │
         │<═════════════════════════════════════════════════════════════│
         │                                                              │
```

### 6.2 Conversation Provider

```dart
// presentation/providers/conversation/active_conversation_provider.dart

@riverpod
class ActiveConversation extends _$ActiveConversation {
  ConversationSocket? _socket;
  AudioService? _audioService;

  @override
  ActiveConversationState build() {
    ref.onDispose(() {
      _cleanup();
    });
    return const ActiveConversationState.initial();
  }

  Future<void> startConversation({
    required String type,
    String? topicId,
    String? scenarioId,
  }) async {
    state = const ActiveConversationState.loading();

    try {
      // 1. Create conversation via API
      final response = await ref.read(conversationApiProvider).createConversation(
        CreateConversationRequest(
          conversationType: type,
          topicId: topicId,
          scenarioId: scenarioId,
        ),
      );

      // 2. Initialize audio service
      _audioService = ref.read(audioServiceProvider);
      await _audioService!.initialize();

      // 3. Connect WebSocket
      final token = await ref.read(secureStorageProvider).getAccessToken();
      _socket = ConversationSocket(
        client: WebSocketClient(),
        sessionId: response.sessionId,
        token: token!,
      );

      await _socket!.connect();

      // 4. Listen to WebSocket events
      _setupListeners();

      state = ActiveConversationState.active(
        sessionId: response.sessionId,
        messages: [],
        isRecording: false,
        isAISpeaking: false,
      );
    } catch (e) {
      state = ActiveConversationState.error(e.toString());
    }
  }

  void _setupListeners() {
    // Transcript stream
    _socket!.transcriptStream.listen((event) {
      state.mapOrNull(active: (s) {
        if (event.isFinal) {
          _addMessage(Message.user(text: event.text));
        } else {
          state = s.copyWith(partialTranscript: event.text);
        }
      });
    });

    // AI Response stream
    _socket!.responseStream.listen((event) {
      event.map(
        (response) {
          _addMessage(Message.assistant(text: response.text));
          if (response.audioBase64 != null) {
            _playAIResponse(response.audioBase64!);
          }
        },
        summary: (summary) {
          // Navigate to summary screen
          ref.read(routerProvider).push('/conversation/${state.sessionId}/summary');
        },
      );
    });

    // Feedback stream
    _socket!.feedbackStream.listen((event) {
      state.mapOrNull(active: (s) {
        _updateLastMessageFeedback(event);
      });
    });

    // Error stream
    _socket!.errorStream.listen((event) {
      // Handle error
      Logger.e('Conversation error: ${event.message}');
    });
  }

  Future<void> startRecording() async {
    state.mapOrNull(active: (s) async {
      state = s.copyWith(isRecording: true);

      await _audioService!.startRecording(
        onAudioChunk: (chunk, sequence) {
          _socket!.sendAudio(chunk, sequence);
        },
      );
    });
  }

  Future<void> stopRecording() async {
    await _audioService!.stopRecording();
    state.mapOrNull(active: (s) {
      state = s.copyWith(isRecording: false);
    });
  }

  Future<void> _playAIResponse(String audioBase64) async {
    state.mapOrNull(active: (s) async {
      state = s.copyWith(isAISpeaking: true);
      await _audioService!.playAudio(audioBase64);
      state = s.copyWith(isAISpeaking: false);
    });
  }

  void _addMessage(Message message) {
    state.mapOrNull(active: (s) {
      state = s.copyWith(
        messages: [...s.messages, message],
        partialTranscript: null,
      );
    });
  }

  Future<void> endConversation() async {
    _socket?.endConversation();
    await _cleanup();
  }

  Future<void> _cleanup() async {
    await _audioService?.stopRecording();
    await _audioService?.stopPlayback();
    await _socket?.disconnect();
    _socket?.dispose();
    _audioService?.dispose();
  }
}

// State
@freezed
class ActiveConversationState with _$ActiveConversationState {
  const factory ActiveConversationState.initial() = _Initial;
  const factory ActiveConversationState.loading() = _Loading;
  const factory ActiveConversationState.active({
    required String sessionId,
    required List<Message> messages,
    required bool isRecording,
    required bool isAISpeaking,
    String? partialTranscript,
  }) = _Active;
  const factory ActiveConversationState.ended({
    required String sessionId,
    required ConversationSummary summary,
  }) = _Ended;
  const factory ActiveConversationState.error(String message) = _Error;
}
```

---

## Provider Dependency Graph

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          PROVIDER DEPENDENCY GRAPH                               │
└─────────────────────────────────────────────────────────────────────────────────┘

                              ┌─────────────────────┐
                              │   UI (Screens)      │
                              └──────────┬──────────┘
                                         │
                      ┌──────────────────┼──────────────────┐
                      │                  │                  │
                      ▼                  ▼                  ▼
            ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
            │ authProvider    │ │conversationProv │ │ progressProvider│
            └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
                     │                   │                   │
                     ▼                   ▼                   ▼
            ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
            │ authRepository  │ │conversationRepo │ │ progressRepo    │
            └────────┬────────┘ └────────┬────────┘ └────────┬────────┘
                     │                   │                   │
        ┌────────────┴────────────┬──────┴───────┬───────────┘
        │                         │              │
        ▼                         ▼              ▼
┌───────────────┐       ┌───────────────┐ ┌───────────────┐
│ apiClient     │       │ wsClient      │ │ audioService  │
│ (Dio)         │       │ (WebSocket)   │ │               │
└───────┬───────┘       └───────────────┘ └───────────────┘
        │
        ▼
┌───────────────┐
│secureStorage  │
│(Tokens)       │
└───────────────┘
```
