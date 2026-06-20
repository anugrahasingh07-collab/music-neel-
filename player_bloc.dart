import 'dart:async';

import 'package:bloc/bloc.dart';
import 'package:equatable/equatable.dart';
import 'package:just_audio/just_audio.dart';

import '../../../domain/entities/entities.dart';

// ── Events ────────────────────────────────────────────────────────────────────
abstract class PlayerEvent extends Equatable {
  const PlayerEvent();
  @override
  List<Object?> get props => [];
}

class PlayerPlayTrackEvent extends PlayerEvent {
  final Track track;
  final List<Track> queue;
  final int queueIndex;
  const PlayerPlayTrackEvent({required this.track, required this.queue, this.queueIndex = 0});
  @override
  List<Object?> get props => [track, queue, queueIndex];
}

class PlayerTogglePlayPauseEvent extends PlayerEvent {}
class PlayerNextEvent extends PlayerEvent {}
class PlayerPreviousEvent extends PlayerEvent {}
class PlayerSeekEvent extends PlayerEvent {
  final Duration position;
  const PlayerSeekEvent(this.position);
  @override
  List<Object?> get props => [position];
}
class PlayerSetVolumeEvent extends PlayerEvent {
  final double volume;
  const PlayerSetVolumeEvent(this.volume);
  @override
  List<Object?> get props => [volume];
}
class PlayerSetShuffleEvent extends PlayerEvent {
  final bool shuffle;
  const PlayerSetShuffleEvent(this.shuffle);
  @override
  List<Object?> get props => [shuffle];
}
class PlayerSetLoopModeEvent extends PlayerEvent {
  final LoopMode mode;
  const PlayerSetLoopModeEvent(this.mode);
  @override
  List<Object?> get props => [mode];
}
class PlayerAddToQueueEvent extends PlayerEvent {
  final Track track;
  const PlayerAddToQueueEvent(this.track);
  @override
  List<Object?> get props => [track];
}
class PlayerStopEvent extends PlayerEvent {}
class _PlayerPositionUpdated extends PlayerEvent {
  final Duration position;
  const _PlayerPositionUpdated(this.position);
  @override
  List<Object?> get props => [position];
}
class _PlayerStateChanged extends PlayerEvent {
  final bool isPlaying;
  final ProcessingState processingState;
  const _PlayerStateChanged(this.isPlaying, this.processingState);
  @override
  List<Object?> get props => [isPlaying, processingState];
}

// ── State ─────────────────────────────────────────────────────────────────────
enum PlaybackStatus { idle, loading, playing, paused, completed, error }

class PlayerState extends Equatable {
  final Track? currentTrack;
  final List<Track> queue;
  final int currentIndex;
  final PlaybackStatus status;
  final Duration position;
  final Duration duration;
  final double volume;
  final bool shuffle;
  final LoopMode loopMode;
  final String? errorMessage;

  const PlayerState({
    this.currentTrack,
    this.queue = const [],
    this.currentIndex = 0,
    this.status = PlaybackStatus.idle,
    this.position = Duration.zero,
    this.duration = Duration.zero,
    this.volume = 1.0,
    this.shuffle = false,
    this.loopMode = LoopMode.off,
    this.errorMessage,
  });

  bool get isPlaying => status == PlaybackStatus.playing;
  bool get isLoading => status == PlaybackStatus.loading;
  double get progress =>
      duration.inMilliseconds > 0 ? position.inMilliseconds / duration.inMilliseconds : 0.0;

  PlayerState copyWith({
    Track? currentTrack,
    List<Track>? queue,
    int? currentIndex,
    PlaybackStatus? status,
    Duration? position,
    Duration? duration,
    double? volume,
    bool? shuffle,
    LoopMode? loopMode,
    String? errorMessage,
  }) =>
      PlayerState(
        currentTrack: currentTrack ?? this.currentTrack,
        queue: queue ?? this.queue,
        currentIndex: currentIndex ?? this.currentIndex,
        status: status ?? this.status,
        position: position ?? this.position,
        duration: duration ?? this.duration,
        volume: volume ?? this.volume,
        shuffle: shuffle ?? this.shuffle,
        loopMode: loopMode ?? this.loopMode,
        errorMessage: errorMessage ?? this.errorMessage,
      );

  @override
  List<Object?> get props => [
        currentTrack,
        queue,
        currentIndex,
        status,
        position,
        duration,
        volume,
        shuffle,
        loopMode,
        errorMessage,
      ];
}

// ── BLoC ──────────────────────────────────────────────────────────────────────
class PlayerBloc extends Bloc<PlayerEvent, PlayerState> {
  final AudioPlayer _player;
  StreamSubscription? _positionSub;
  StreamSubscription? _playerStateSub;
  StreamSubscription? _durationSub;

  PlayerBloc() : _player = AudioPlayer(), super(const PlayerState()) {
    on<PlayerPlayTrackEvent>(_onPlayTrack);
    on<PlayerTogglePlayPauseEvent>(_onTogglePlayPause);
    on<PlayerNextEvent>(_onNext);
    on<PlayerPreviousEvent>(_onPrevious);
    on<PlayerSeekEvent>(_onSeek);
    on<PlayerSetVolumeEvent>(_onSetVolume);
    on<PlayerSetShuffleEvent>(_onSetShuffle);
    on<PlayerSetLoopModeEvent>(_onSetLoopMode);
    on<PlayerAddToQueueEvent>(_onAddToQueue);
    on<PlayerStopEvent>(_onStop);
    on<_PlayerPositionUpdated>(_onPositionUpdated);
    on<_PlayerStateChanged>(_onPlayerStateChanged);

    _positionSub = _player.positionStream.listen(
      (pos) => add(_PlayerPositionUpdated(pos)),
    );
    _playerStateSub = _player.playerStateStream.listen(
      (ps) => add(_PlayerStateChanged(ps.playing, ps.processingState)),
    );
  }

  Future<void> _onPlayTrack(PlayerPlayTrackEvent event, Emitter<PlayerState> emit) async {
    emit(state.copyWith(
      currentTrack: event.track,
      queue: event.queue,
      currentIndex: event.queueIndex,
      status: PlaybackStatus.loading,
    ));
    try {
      final path = event.track.filePath;
      if (path != null) {
        await _player.setFilePath(path);
      }
      await _player.play();
      final dur = _player.duration ?? Duration.zero;
      emit(state.copyWith(status: PlaybackStatus.playing, duration: dur));
    } catch (e) {
      emit(state.copyWith(status: PlaybackStatus.error, errorMessage: e.toString()));
    }
  }

  Future<void> _onTogglePlayPause(
      PlayerTogglePlayPauseEvent event, Emitter<PlayerState> emit) async {
    if (_player.playing) {
      await _player.pause();
    } else {
      await _player.play();
    }
  }

  Future<void> _onNext(PlayerNextEvent event, Emitter<PlayerState> emit) async {
    if (state.queue.isEmpty) return;
    final next = (state.currentIndex + 1) % state.queue.length;
    add(PlayerPlayTrackEvent(
      track: state.queue[next],
      queue: state.queue,
      queueIndex: next,
    ));
  }

  Future<void> _onPrevious(PlayerPreviousEvent event, Emitter<PlayerState> emit) async {
    if (state.position.inSeconds > 3) {
      await _player.seek(Duration.zero);
      return;
    }
    if (state.queue.isEmpty) return;
    final prev = (state.currentIndex - 1 + state.queue.length) % state.queue.length;
    add(PlayerPlayTrackEvent(
      track: state.queue[prev],
      queue: state.queue,
      queueIndex: prev,
    ));
  }

  Future<void> _onSeek(PlayerSeekEvent event, Emitter<PlayerState> emit) async {
    await _player.seek(event.position);
  }

  Future<void> _onSetVolume(PlayerSetVolumeEvent event, Emitter<PlayerState> emit) async {
    await _player.setVolume(event.volume);
    emit(state.copyWith(volume: event.volume));
  }

  Future<void> _onSetShuffle(PlayerSetShuffleEvent event, Emitter<PlayerState> emit) async {
    await _player.setShuffleModeEnabled(event.shuffle);
    emit(state.copyWith(shuffle: event.shuffle));
  }

  Future<void> _onSetLoopMode(PlayerSetLoopModeEvent event, Emitter<PlayerState> emit) async {
    await _player.setLoopMode(event.mode);
    emit(state.copyWith(loopMode: event.mode));
  }

  Future<void> _onAddToQueue(PlayerAddToQueueEvent event, Emitter<PlayerState> emit) async {
    emit(state.copyWith(queue: [...state.queue, event.track]));
  }

  Future<void> _onStop(PlayerStopEvent event, Emitter<PlayerState> emit) async {
    await _player.stop();
    emit(const PlayerState());
  }

  void _onPositionUpdated(_PlayerPositionUpdated event, Emitter<PlayerState> emit) {
    emit(state.copyWith(position: event.position));
  }

  void _onPlayerStateChanged(_PlayerStateChanged event, Emitter<PlayerState> emit) {
    if (event.isPlaying) {
      emit(state.copyWith(status: PlaybackStatus.playing));
    } else if (event.processingState == ProcessingState.completed) {
      emit(state.copyWith(status: PlaybackStatus.completed));
      add(PlayerNextEvent());
    } else {
      emit(state.copyWith(status: PlaybackStatus.paused));
    }
  }

  @override
  Future<void> close() {
    _positionSub?.cancel();
    _playerStateSub?.cancel();
    _durationSub?.cancel();
    _player.dispose();
    return super.close();
  }
}
