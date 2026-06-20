import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../blocs/player/player_bloc.dart';
import '../../widgets/mini_player.dart';

class AppShell extends StatelessWidget {
  final Widget child;
  const AppShell({super.key, required this.child});

  static const _tabs = [
    (icon: Icons.home_rounded, label: 'Home', path: '/home'),
    (icon: Icons.library_music_rounded, label: 'Library', path: '/library'),
    (icon: Icons.queue_music_rounded, label: 'Playlists', path: '/playlists'),
    (icon: Icons.auto_awesome_rounded, label: 'Discover', path: '/recommendations'),
    (icon: Icons.bar_chart_rounded, label: 'Stats', path: '/statistics'),
  ];

  int _indexFromPath(String location) {
    for (var i = 0; i < _tabs.length; i++) {
      if (location.startsWith(_tabs[i].path)) return i;
    }
    return 0;
  }

  @override
  Widget build(BuildContext context) {
    final location = GoRouterState.of(context).matchedLocation;
    final selectedIndex = _indexFromPath(location);

    return Scaffold(
      body: Stack(
        children: [
          Padding(
            padding: const EdgeInsets.only(bottom: 0),
            child: child,
          ),
        ],
      ),
      bottomNavigationBar: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Mini player sits above nav bar
          BlocBuilder<PlayerBloc, PlayerState>(
            buildWhen: (prev, curr) => prev.currentTrack != curr.currentTrack,
            builder: (context, playerState) {
              if (playerState.currentTrack == null) return const SizedBox.shrink();
              return MiniPlayer(playerState: playerState);
            },
          ),
          NavigationBar(
            selectedIndex: selectedIndex,
            onDestinationSelected: (i) => context.go(_tabs[i].path),
            destinations: _tabs
                .map(
                  (t) => NavigationDestination(
                    icon: Icon(t.icon),
                    label: t.label,
                  ),
                )
                .toList(),
          ),
        ],
      ),
    );
  }
}
