import 'package:equatable/equatable.dart';

// ── Track ─────────────────────────────────────────────────────────────────────
class Track extends Equatable {
  final String id;
  final String title;
  final String? artistId;
  final String? albumId;
  final String? artistName;
  final String? albumName;
  final int? trackNumber;
  final int? durationMs;
  final String? filePath;
  final String? fileFormat;
  final String? genre;
  final int? year;
  final String? artworkPath;
  final String? artworkUrl;
  final int playCount;
  final bool isLoved;

  const Track({
    required this.id,
    required this.title,
    this.artistId,
    this.albumId,
    this.artistName,
    this.albumName,
    this.trackNumber,
    this.durationMs,
    this.filePath,
    this.fileFormat,
    this.genre,
    this.year,
    this.artworkPath,
    this.artworkUrl,
    this.playCount = 0,
    this.isLoved = false,
  });

  String get durationFormatted {
    if (durationMs == null) return '--:--';
    final total = durationMs! ~/ 1000;
    final m = total ~/ 60;
    final s = total % 60;
    return '$m:${s.toString().padLeft(2, '0')}';
  }

  Track copyWith({bool? isLoved, int? playCount}) => Track(
        id: id,
        title: title,
        artistId: artistId,
        albumId: albumId,
        artistName: artistName,
        albumName: albumName,
        trackNumber: trackNumber,
        durationMs: durationMs,
        filePath: filePath,
        fileFormat: fileFormat,
        genre: genre,
        year: year,
        artworkPath: artworkPath,
        artworkUrl: artworkUrl,
        playCount: playCount ?? this.playCount,
        isLoved: isLoved ?? this.isLoved,
      );

  @override
  List<Object?> get props => [id, title, artistId, albumId, durationMs, isLoved, playCount];
}

// ── Album ─────────────────────────────────────────────────────────────────────
class Album extends Equatable {
  final String id;
  final String title;
  final String? artistId;
  final String? artistName;
  final int? year;
  final String? genre;
  final String? artworkUrl;
  final int? totalTracks;

  const Album({
    required this.id,
    required this.title,
    this.artistId,
    this.artistName,
    this.year,
    this.genre,
    this.artworkUrl,
    this.totalTracks,
  });

  @override
  List<Object?> get props => [id, title, artistId];
}

// ── Artist ────────────────────────────────────────────────────────────────────
class Artist extends Equatable {
  final String id;
  final String name;
  final String? imageUrl;
  final String? bio;

  const Artist({required this.id, required this.name, this.imageUrl, this.bio});

  @override
  List<Object?> get props => [id, name];
}

// ── Playlist ─────────────────────────────────────────────────────────────────
class Playlist extends Equatable {
  final String id;
  final String name;
  final String? description;
  final int trackCount;
  final String? artworkUrl;

  const Playlist({
    required this.id,
    required this.name,
    this.description,
    this.trackCount = 0,
    this.artworkUrl,
  });

  @override
  List<Object?> get props => [id, name, trackCount];
}

// ── Recommendation ────────────────────────────────────────────────────────────
class Recommendation extends Equatable {
  final String id;
  final String trackTitle;
  final String artistName;
  final String? albumName;
  final String? genre;
  final double score;
  final String? musicVideoUrl;
  final String source;
  final DateTime dateAdded;

  const Recommendation({
    required this.id,
    required this.trackTitle,
    required this.artistName,
    this.albumName,
    this.genre,
    required this.score,
    this.musicVideoUrl,
    required this.source,
    required this.dateAdded,
  });

  @override
  List<Object?> get props => [id, trackTitle, artistName];
}

// ── User ──────────────────────────────────────────────────────────────────────
class AppUser extends Equatable {
  final String id;
  final String username;
  final String? email;
  final String? lbUsername;
  final bool lbConnected;

  const AppUser({
    required this.id,
    required this.username,
    this.email,
    this.lbUsername,
    this.lbConnected = false,
  });

  @override
  List<Object?> get props => [id, username, lbConnected];
}
