import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:just_audio_background/just_audio_background.dart';

import 'core/di/injection.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_theme.dart';
import 'presentation/blocs/auth/auth_bloc.dart';
import 'presentation/blocs/player/player_bloc.dart';
import 'presentation/blocs/theme/theme_cubit.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Background audio support
  await JustAudioBackground.init(
    androidNotificationChannelId: 'com.openmusicbrainz.audio',
    androidNotificationChannelName: 'OpenMusicBrainz',
    androidNotificationOngoing: true,
    androidShowNotificationBadge: true,
  );

  // Dependency injection
  await configureDependencies();

  runApp(const OpenMusicBrainzApp());
}

class OpenMusicBrainzApp extends StatelessWidget {
  const OpenMusicBrainzApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiBlocProvider(
      providers: [
        BlocProvider(create: (_) => getIt<ThemeCubit>()),
        BlocProvider(create: (_) => getIt<AuthBloc>()..add(AuthCheckStatusEvent())),
        BlocProvider(create: (_) => getIt<PlayerBloc>()),
      ],
      child: BlocBuilder<ThemeCubit, ThemeMode>(
        builder: (context, themeMode) {
          return MaterialApp.router(
            title: 'OpenMusicBrainz',
            debugShowCheckedModeBanner: false,
            theme: AppTheme.light(),
            darkTheme: AppTheme.dark(),
            themeMode: themeMode,
            routerConfig: AppRouter.router,
          );
        },
      ),
    );
  }
}
