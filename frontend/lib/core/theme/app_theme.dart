import 'package:flutter/material.dart';

class AppTheme {
  static ThemeData get theme {
    const background = Color(0xFF0B1020);
    const surface = Color(0xFF11192D);
    const elevated = Color(0xFF16213A);
    const accent = Color(0xFF3DD9B4);
    const border = Color(0xFF22304F);
    const text = Color(0xFFE6EDF7);
    const muted = Color(0xFF94A6C8);

    final base = ThemeData.dark(useMaterial3: true);

    return base.copyWith(
      scaffoldBackgroundColor: background,
      colorScheme: const ColorScheme.dark(
        primary: accent,
        secondary: Color(0xFF57A6FF),
        surface: surface,
        error: Color(0xFFFF6B6B),
      ),
      textTheme: base.textTheme.apply(
        bodyColor: text,
        displayColor: text,
      ),
      cardTheme: const CardThemeData(
        color: surface,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.all(Radius.circular(16)),
          side: BorderSide(color: border),
        ),
      ),
      dividerColor: border,
      appBarTheme: const AppBarTheme(
        backgroundColor: background,
        foregroundColor: text,
        elevation: 0,
      ),
      iconTheme: const IconThemeData(color: text),
      chipTheme: base.chipTheme.copyWith(
        backgroundColor: elevated,
        side: const BorderSide(color: border),
      ),
      dataTableTheme: const DataTableThemeData(
        headingRowColor: WidgetStatePropertyAll(elevated),
        dataRowColor: WidgetStatePropertyAll(surface),
        dividerThickness: 0.4,
      ),
      inputDecorationTheme: const InputDecorationTheme(
        filled: true,
        fillColor: elevated,
        enabledBorder: OutlineInputBorder(
          borderSide: BorderSide(color: border),
          borderRadius: BorderRadius.all(Radius.circular(12)),
        ),
        focusedBorder: OutlineInputBorder(
          borderSide: BorderSide(color: accent),
          borderRadius: BorderRadius.all(Radius.circular(12)),
        ),
      ),
    );
  }
}
