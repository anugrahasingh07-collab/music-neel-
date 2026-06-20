import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../blocs/player/player_bloc.dart';

class MiniPlayer extends StatelessWidget {
  final PlayerState playerState;
  const MiniPlayer({super.key, required this.playerState});

  @override
  Widget build(BuildContext context) {
    final track = playerState.currentTrack!;
    final cs = Theme.of(context).colorScheme;

    return GestureDetector(
      onTap: () => context.push('/now-playing'),
      child: Container(
        height: 72,
        margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
        decoration: BoxDecoration(
          color: cs.surfaceContainerHighest,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.15),
              blurRadius: 16,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(16),
          child: Stack(
            children: [
              // Progress bar along bottom
              Positioned(
                bottom: 0,
                left: 0,
                right: 0,
                child: LinearProgressIndicator(
                  value: playerState.progress,
                  backgroundColor: cs.outline,
                  valueColor: AlwaysStoppedAnimation(cs.primary),
                  minHeight: 2,
                ),
              ),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: Row(
                  children: [
                    // Artwork
                    ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: Container(
                        width: 44,
                        height: 44,
                        color: cs.outline,
                        child: const Icon(Icons.music_note_rounded, size: 24),
                      ),
                    ),
                    const SizedBox(width: 12),

                    // Title + artist
                    Expanded(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            track.title,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
                          ),
                          if (track.artistName != null)
                            Text(
                              track.artistName!,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                fontSize: 12,
                                color: Theme.of(context).colorScheme.onSurfaceVariant,
                              ),
                            ),
                        ],
                      ),
                    ),

                    // Controls
                    IconButton(
                      icon: const Icon(Icons.skip_previous_rounded),
                      onPressed: () => context.read<PlayerBloc>().add(PlayerPreviousEvent()),
                    ),
                    IconButton(
                      icon: Icon(
                        playerState.isPlaying ? Icons.pause_circle_filled_rounded : Icons.play_circle_filled_rounded,
                        size: 36,
                        color: cs.primary,
                      ),
                      onPressed: () => context.read<PlayerBloc>().add(PlayerTogglePlayPauseEvent()),
                    ),
                    IconButton(
                      icon: const Icon(Icons.skip_next_rounded),
                      onPressed: () => context.read<PlayerBloc>().add(PlayerNextEvent()),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
