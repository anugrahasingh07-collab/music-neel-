import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:just_audio/just_audio.dart';

import '../../blocs/player/player_bloc.dart';

class NowPlayingPage extends StatefulWidget {
  const NowPlayingPage({super.key});

  @override
  State<NowPlayingPage> createState() => _NowPlayingPageState();
}

class _NowPlayingPageState extends State<NowPlayingPage> {
  bool _showEqualizer = false;
  final List<double> _eqBands = List.filled(10, 0.0);
  final List<String> _bandLabels = ['32', '64', '125', '250', '500', '1k', '2k', '4k', '8k', '16k'];

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;

    return Scaffold(
      backgroundColor: cs.surface,
      body: BlocBuilder<PlayerBloc, PlayerState>(
        builder: (context, state) {
          final track = state.currentTrack;
          if (track == null) {
            context.pop();
            return const SizedBox.shrink();
          }

          return SafeArea(
            child: Column(
              children: [
                // ── Top bar ──────────────────────────────────────────────
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  child: Row(
                    children: [
                      IconButton(
                        icon: const Icon(Icons.keyboard_arrow_down_rounded, size: 32),
                        onPressed: () => context.pop(),
                      ),
                      const Spacer(),
                      Text(
                        'Now Playing',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                          color: cs.onSurface,
                        ),
                      ),
                      const Spacer(),
                      IconButton(
                        icon: Icon(
                          Icons.equalizer_rounded,
                          color: _showEqualizer ? cs.primary : cs.onSurfaceVariant,
                        ),
                        onPressed: () => setState(() => _showEqualizer = !_showEqualizer),
                      ),
                    ],
                  ),
                ),

                Expanded(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: Column(
                      children: [
                        const SizedBox(height: 24),

                        // ── Artwork ─────────────────────────────────────
                        Hero(
                          tag: 'artwork_${track.id}',
                          child: Container(
                            width: 280,
                            height: 280,
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(24),
                              color: cs.surfaceContainerHighest,
                              boxShadow: [
                                BoxShadow(
                                  color: cs.primary.withOpacity(0.3),
                                  blurRadius: 40,
                                  offset: const Offset(0, 16),
                                ),
                              ],
                            ),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(24),
                              child: const Icon(Icons.music_note_rounded, size: 80),
                            ),
                          ),
                        ),

                        const SizedBox(height: 32),

                        // ── Track info ───────────────────────────────────
                        Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    track.title,
                                    style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w700),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                  const SizedBox(height: 4),
                                  Text(
                                    track.artistName ?? 'Unknown Artist',
                                    style: TextStyle(fontSize: 16, color: cs.onSurfaceVariant),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                ],
                              ),
                            ),
                            IconButton(
                              icon: Icon(
                                track.isLoved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                                color: track.isLoved ? cs.primary : cs.onSurfaceVariant,
                              ),
                              onPressed: () {
                                // Toggle love
                              },
                            ),
                          ],
                        ),

                        const SizedBox(height: 24),

                        // ── Seek bar ─────────────────────────────────────
                        Column(
                          children: [
                            SliderTheme(
                              data: SliderTheme.of(context).copyWith(trackHeight: 4),
                              child: Slider(
                                value: state.position.inMilliseconds.toDouble(),
                                max: state.duration.inMilliseconds.toDouble().clamp(1, double.infinity),
                                onChanged: (v) => context
                                    .read<PlayerBloc>()
                                    .add(PlayerSeekEvent(Duration(milliseconds: v.toInt()))),
                              ),
                            ),
                            Padding(
                              padding: const EdgeInsets.symmetric(horizontal: 4),
                              child: Row(
                                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                children: [
                                  Text(_fmt(state.position),
                                      style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant)),
                                  Text(_fmt(state.duration),
                                      style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant)),
                                ],
                              ),
                            ),
                          ],
                        ),

                        const SizedBox(height: 8),

                        // ── Controls ─────────────────────────────────────
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                          children: [
                            IconButton(
                              icon: Icon(
                                Icons.shuffle_rounded,
                                color: state.shuffle ? cs.primary : cs.onSurfaceVariant,
                              ),
                              onPressed: () => context
                                  .read<PlayerBloc>()
                                  .add(PlayerSetShuffleEvent(!state.shuffle)),
                            ),
                            IconButton(
                              iconSize: 40,
                              icon: const Icon(Icons.skip_previous_rounded),
                              onPressed: () =>
                                  context.read<PlayerBloc>().add(PlayerPreviousEvent()),
                            ),
                            Container(
                              width: 68,
                              height: 68,
                              decoration: BoxDecoration(
                                color: cs.primary,
                                shape: BoxShape.circle,
                              ),
                              child: IconButton(
                                iconSize: 36,
                                color: cs.onPrimary,
                                icon: Icon(
                                  state.isPlaying
                                      ? Icons.pause_rounded
                                      : Icons.play_arrow_rounded,
                                ),
                                onPressed: () => context
                                    .read<PlayerBloc>()
                                    .add(PlayerTogglePlayPauseEvent()),
                              ),
                            ),
                            IconButton(
                              iconSize: 40,
                              icon: const Icon(Icons.skip_next_rounded),
                              onPressed: () =>
                                  context.read<PlayerBloc>().add(PlayerNextEvent()),
                            ),
                            IconButton(
                              icon: Icon(
                                _loopIcon(state.loopMode),
                                color: state.loopMode != LoopMode.off
                                    ? cs.primary
                                    : cs.onSurfaceVariant,
                              ),
                              onPressed: () {
                                final next = LoopMode.values[
                                    (state.loopMode.index + 1) % LoopMode.values.length];
                                context.read<PlayerBloc>().add(PlayerSetLoopModeEvent(next));
                              },
                            ),
                          ],
                        ),

                        const SizedBox(height: 16),

                        // ── Volume ───────────────────────────────────────
                        Row(
                          children: [
                            Icon(Icons.volume_down_rounded, color: cs.onSurfaceVariant, size: 20),
                            Expanded(
                              child: Slider(
                                value: state.volume,
                                onChanged: (v) => context
                                    .read<PlayerBloc>()
                                    .add(PlayerSetVolumeEvent(v)),
                              ),
                            ),
                            Icon(Icons.volume_up_rounded, color: cs.onSurfaceVariant, size: 20),
                          ],
                        ),

                        // ── Equalizer panel ───────────────────────────────
                        if (_showEqualizer) _buildEqualizer(context, cs),

                        const SizedBox(height: 32),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildEqualizer(BuildContext context, ColorScheme cs) {
    return Container(
      margin: const EdgeInsets.only(top: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: cs.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Equalizer', style: TextStyle(fontWeight: FontWeight.w600, color: cs.onSurface)),
          const SizedBox(height: 12),
          SizedBox(
            height: 160,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: List.generate(_eqBands.length, (i) {
                return Expanded(
                  child: Column(
                    children: [
                      Expanded(
                        child: RotatedBox(
                          quarterTurns: 3,
                          child: Slider(
                            value: _eqBands[i],
                            min: -12,
                            max: 12,
                            divisions: 24,
                            onChanged: (v) => setState(() => _eqBands[i] = v),
                          ),
                        ),
                      ),
                      Text(
                        _bandLabels[i],
                        style: TextStyle(fontSize: 9, color: cs.onSurfaceVariant),
                      ),
                    ],
                  ),
                );
              }),
            ),
          ),
          const SizedBox(height: 8),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              TextButton(
                onPressed: () => setState(() {
                  for (var i = 0; i < _eqBands.length; i++) _eqBands[i] = 0;
                }),
                child: const Text('Flat'),
              ),
              Text(
                'Preamp: 0 dB',
                style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant),
              ),
            ],
          ),
        ],
      ),
    );
  }

  String _fmt(Duration d) {
    final m = d.inMinutes.remainder(60).toString().padLeft(2, '0');
    final s = d.inSeconds.remainder(60).toString().padLeft(2, '0');
    return '$m:$s';
  }

  IconData _loopIcon(LoopMode mode) {
    switch (mode) {
      case LoopMode.off:
        return Icons.repeat_rounded;
      case LoopMode.all:
        return Icons.repeat_rounded;
      case LoopMode.one:
        return Icons.repeat_one_rounded;
    }
  }
}
