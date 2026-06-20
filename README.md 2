# 🎵 Open Music Ecosystem

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Flutter](https://img.shields.io/badge/Flutter-3.19+-blue.svg)](https://flutter.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green.svg)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)

A fully open-source, cross-platform music ecosystem consisting of two powerful applications:

| App | Description |
|-----|-------------|
| **OpenMusicBrainz** | Full-featured music player with ListenBrainz integration & AI recommendations |
| **Media Library Manager** | Desktop/mobile tool to organize, deduplicate, and manage audio libraries |

---

## 📦 Repository Structure

```
open-music-ecosystem/
├── open_music_brainz/        # Flutter music player app
├── media_library_manager/    # Flutter media organizer app
├── backend/                  # FastAPI backend (shared)
├── shared/                   # Shared assets & utilities
├── docs/                     # Full API & architecture docs
├── .github/                  # CI/CD workflows
├── docker-compose.yml        # One-command local stack
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Flutter 3.19+ (`flutter doctor` should pass)
- Python 3.11+
- Docker & Docker Compose (optional, for backend)

### 1. Clone
```bash
git clone https://github.com/your-org/open-music-ecosystem.git
cd open-music-ecosystem
```

### 2. Start Backend (Docker)
```bash
docker-compose up -d
# API available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 3. Run OpenMusicBrainz
```bash
cd open_music_brainz
flutter pub get
flutter run
```

### 4. Run Media Library Manager
```bash
cd media_library_manager
flutter pub get
flutter run
```

---

## 📱 Supported Platforms

| Platform | OpenMusicBrainz | Media Library Manager |
|----------|:-:|:-:|
| Android  | ✅ | ✅ |
| iOS      | ✅ | ✅ |
| Windows  | ✅ | ✅ |
| macOS    | ✅ | ✅ |
| Linux    | ✅ | ✅ |

---

## 🎯 Features

### OpenMusicBrainz
- 🎵 Offline playback (MP3, FLAC, WAV, OGG, M4A, AAC)
- 📂 Auto folder scanning & library creation
- 🖼️ Album artwork extraction
- 🎛️ 10-band equalizer
- 📋 Playlist management
- 📝 Lyrics support (LRC & plain text)
- 🌙 Dark / Light themes
- 🔗 ListenBrainz OAuth + auto scrobbling
- 📊 Play history sync & statistics
- 🤖 AI-powered music recommendations
- 📤 Export recommendations (DOCX, Markdown, JSON)

### Media Library Manager
- 📥 Import exported recommendations from App 1
- 🔍 Duplicate detection (audio fingerprinting)
- ✏️ Full metadata editor (ID3, Vorbis, MP4 tags)
- 🖼️ Artwork management & embedding
- 📁 Folder sync & auto-organization
- 💾 Library backup & restore
- 🔗 Deep integration with OpenMusicBrainz

---

## 🏗️ Architecture

Both apps follow **Clean Architecture** with **MVVM** pattern:

```
lib/
├── core/           # Constants, errors, network, utilities
├── data/           # Datasources, models, repository implementations
├── domain/         # Entities, repository interfaces, use cases
└── presentation/   # BLoC state management, pages, widgets
```

Backend follows a **layered FastAPI** structure with async SQLAlchemy.

---

## 🧪 Testing

```bash
# Flutter unit & widget tests
cd open_music_brainz && flutter test

# Backend tests
cd backend && pytest --cov=app tests/
```

---

## 🐳 Docker

```bash
# Full stack
docker-compose up

# Backend only
docker-compose up backend

# With PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:pass@db/music docker-compose up
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push (`git push origin feat/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for detailed guidelines.
