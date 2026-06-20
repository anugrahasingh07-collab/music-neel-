import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../blocs/auth/auth_bloc.dart';

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;

    return Scaffold(
      body: CustomScrollView(
        slivers: [
          SliverAppBar.large(
            title: const Text('OpenMusicBrainz'),
            actions: [
              IconButton(
                icon: const Icon(Icons.search_rounded),
                onPressed: () {
                  showSearch(context: context, delegate: _MusicSearchDelegate());
                },
              ),
              IconButton(
                icon: const Icon(Icons.settings_rounded),
                onPressed: () => Navigator.of(context).pushNamed('/settings'),
              ),
            ],
          ),
          SliverPadding(
            padding: const EdgeInsets.all(16),
            sliver: SliverList(
              delegate: SliverChildListDelegate([
                _SectionHeader(title: 'Recently Played'),
                const SizedBox(height: 12),
                SizedBox(
                  height: 180,
                  child: ListView.builder(
                    scrollDirection: Axis.horizontal,
                    itemCount: 10,
                    itemBuilder: (context, i) => _AlbumCard(index: i),
                  ),
                ),
                const SizedBox(height: 24),
                _SectionHeader(title: 'Quick Picks'),
                const SizedBox(height: 12),
                ...List.generate(6, (i) => _TrackTile(index: i)),
                const SizedBox(height: 24),
                _SectionHeader(title: 'Top Artists'),
                const SizedBox(height: 12),
                SizedBox(
                  height: 110,
                  child: ListView.builder(
                    scrollDirection: Axis.horizontal,
                    itemCount: 8,
                    itemBuilder: (context, i) => _ArtistChip(index: i),
                  ),
                ),
                const SizedBox(height: 120),
              ]),
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  final String title;
  const _SectionHeader({required this.title});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(title,
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
        TextButton(onPressed: () {}, child: const Text('See all')),
      ],
    );
  }
}

class _AlbumCard extends StatelessWidget {
  final int index;
  const _AlbumCard({required this.index});

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    return Container(
      width: 140,
      margin: const EdgeInsets.only(right: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(12),
            child: Container(
              width: 140,
              height: 140,
              color: cs.surfaceContainerHighest,
              child: Icon(Icons.album_rounded, size: 48, color: cs.onSurfaceVariant),
            ),
          ),
          const SizedBox(height: 6),
          Text('Album ${index + 1}',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
          Text('Artist',
              maxLines: 1,
              style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant)),
        ],
      ),
    );
  }
}

class _TrackTile extends StatelessWidget {
  final int index;
  const _TrackTile({required this.index});

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    return ListTile(
      contentPadding: const EdgeInsets.symmetric(horizontal: 0, vertical: 2),
      leading: ClipRRect(
        borderRadius: BorderRadius.circular(8),
        child: Container(
          width: 48,
          height: 48,
          color: cs.surfaceContainerHighest,
          child: Icon(Icons.music_note_rounded, color: cs.onSurfaceVariant),
        ),
      ),
      title: Text('Track ${index + 1}',
          style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
      subtitle: Text('Artist • Album',
          style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant)),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text('3:45', style: TextStyle(fontSize: 12, color: cs.onSurfaceVariant)),
          const SizedBox(width: 4),
          Icon(Icons.more_vert_rounded, color: cs.onSurfaceVariant),
        ],
      ),
      onTap: () {},
    );
  }
}

class _ArtistChip extends StatelessWidget {
  final int index;
  const _ArtistChip({required this.index});

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;
    return Container(
      width: 90,
      margin: const EdgeInsets.only(right: 12),
      child: Column(
        children: [
          CircleAvatar(
            radius: 36,
            backgroundColor: cs.surfaceContainerHighest,
            child: Icon(Icons.person_rounded, size: 32, color: cs.onSurfaceVariant),
          ),
          const SizedBox(height: 6),
          Text('Artist ${index + 1}',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w500)),
        ],
      ),
    );
  }
}

class _MusicSearchDelegate extends SearchDelegate<String> {
  @override
  List<Widget> buildActions(BuildContext context) =>
      [IconButton(icon: const Icon(Icons.clear), onPressed: () => query = '')];

  @override
  Widget buildLeading(BuildContext context) =>
      IconButton(icon: const Icon(Icons.arrow_back), onPressed: () => close(context, ''));

  @override
  Widget buildResults(BuildContext context) => const Center(child: Text('No results'));

  @override
  Widget buildSuggestions(BuildContext context) =>
      const Center(child: Text('Search tracks, albums, artists…'));
}
