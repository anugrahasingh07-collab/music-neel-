import 'package:flutter/material.dart';

/// OpenMusicBrainz visual identity:
/// Deep slate darks, warm amber accent, Inter typeface.
/// One risk: the Now Playing screen uses a full-bleed adaptive
/// palette extracted from the album artwork at runtime.
class AppTheme {
  AppTheme._();

  // ── Colour tokens ──────────────────────────────────────────────────────────
  static const Color _amber = Color(0xFFFFAB40);
  static const Color _amberDark = Color(0xFFFF8F00);
  static const Color _surfaceDark = Color(0xFF121318);
  static const Color _surfaceDark2 = Color(0xFF1C1E26);
  static const Color _surfaceDark3 = Color(0xFF252830);
  static const Color _onDark = Color(0xFFF0F0F5);
  static const Color _onDarkMuted = Color(0xFF9096A8);

  static const Color _surfaceLight = Color(0xFFF6F7FB);
  static const Color _surfaceLight2 = Color(0xFFFFFFFF);
  static const Color _onLight = Color(0xFF111217);
  static const Color _onLightMuted = Color(0xFF6B7280);

  // ── Dark theme ──────────────────────────────────────────────────────────────
  static ThemeData dark() {
    final colorScheme = ColorScheme.dark(
      primary: _amber,
      onPrimary: Colors.black,
      secondary: _amberDark,
      surface: _surfaceDark,
      surfaceContainerHighest: _surfaceDark3,
      onSurface: _onDark,
      onSurfaceVariant: _onDarkMuted,
      outline: _surfaceDark3,
      error: const Color(0xFFCF6679),
    );
    return _base(colorScheme, Brightness.dark);
  }

  // ── Light theme ──────────────────────────────────────────────────────────────
  static ThemeData light() {
    final colorScheme = ColorScheme.light(
      primary: _amberDark,
      onPrimary: Colors.white,
      secondary: _amber,
      surface: _surfaceLight,
      surfaceContainerHighest: _surfaceLight2,
      onSurface: _onLight,
      onSurfaceVariant: _onLightMuted,
      outline: const Color(0xFFE5E7EB),
      error: const Color(0xFFB00020),
    );
    return _base(colorScheme, Brightness.light);
  }

  static ThemeData _base(ColorScheme cs, Brightness brightness) {
    return ThemeData(
      useMaterial3: true,
      colorScheme: cs,
      brightness: brightness,
      fontFamily: 'Inter',

      // AppBar
      appBarTheme: AppBarTheme(
        backgroundColor: cs.surface,
        foregroundColor: cs.onSurface,
        elevation: 0,
        scrolledUnderElevation: 1,
        centerTitle: false,
        titleTextStyle: TextStyle(
          fontFamily: 'Inter',
          fontSize: 20,
          fontWeight: FontWeight.w600,
          color: cs.onSurface,
        ),
      ),

      // Navigation bar
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: cs.surface,
        indicatorColor: cs.primary.withOpacity(0.15),
        iconTheme: WidgetStateProperty.resolveWith((states) {
          if (states.contains(WidgetState.selected)) {
            return IconThemeData(color: cs.primary);
          }
          return IconThemeData(color: cs.onSurfaceVariant);
        }),
        labelTextStyle: WidgetStateProperty.resolveWith((states) {
          final base = TextStyle(fontFamily: 'Inter', fontSize: 11, fontWeight: FontWeight.w500);
          if (states.contains(WidgetState.selected)) {
            return base.copyWith(color: cs.primary);
          }
          return base.copyWith(color: cs.onSurfaceVariant);
        }),
      ),

      // Cards
      cardTheme: CardTheme(
        color: cs.surfaceContainerHighest,
        elevation: 0,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        margin: EdgeInsets.zero,
      ),

      // List tiles
      listTileTheme: ListTileThemeData(
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      ),

      // Buttons
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: cs.primary,
          foregroundColor: cs.onPrimary,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
          textStyle: const TextStyle(fontFamily: 'Inter', fontSize: 15, fontWeight: FontWeight.w600),
        ),
      ),

      // Input
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: cs.surfaceContainerHighest,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: BorderSide.none,
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      ),

      // Chip
      chipTheme: ChipThemeData(
        backgroundColor: cs.surfaceContainerHighest,
        selectedColor: cs.primary.withOpacity(0.2),
        labelStyle: TextStyle(fontFamily: 'Inter', fontSize: 13, color: cs.onSurface),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        side: BorderSide.none,
      ),

      // Sliders (used for seek bar & EQ)
      sliderTheme: SliderThemeData(
        activeTrackColor: cs.primary,
        inactiveTrackColor: cs.primary.withOpacity(0.2),
        thumbColor: cs.primary,
        overlayColor: cs.primary.withOpacity(0.12),
        trackHeight: 3,
      ),

      // Divider
      dividerTheme: DividerThemeData(color: cs.outline, thickness: 0.5, space: 1),
    );
  }
}
