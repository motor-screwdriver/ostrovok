import 'package:flutter/material.dart';

/// Палитра Островка (токены из CSS ostrovok.ru): зелёный «мохито» — бренд, ультрамарин — действие.
abstract final class Palette {
  /// Тёплая бумага с зелёным подтоном — вместо мёртвого серого.
  static const page = Color(0xFFF6F8F4);
  static const surface = Color(0xFFFFFFFF);
  static const line = Color(0xFFE8E8E8);
  static const ink = Color(0xFF111111);
  static const ink2 = Color(0xFF464A4F);

  /// Только иконки, рамки, плейсхолдеры: для текста контраст ниже AA.
  static const ink3 = Color(0xFF8A8D91);

  static const blue = Color(0xFF0A4FEC);
  static const blueDark = Color(0xFF0236C7);
  static const blueTint = Color(0xFFEAF2FF);

  static const green = Color(0xFFACEF81);
  static const greenTint = Color(0xFFE3FAD5);
  static const greenInk = Color(0xFF237A16);

  static const red = Color(0xFFCE2121);
  static const redTint = Color(0xFFFBE7E7);

  static const amber = Color(0xFFB86E00);
  static const amberTint = Color(0xFFFFF1D6);

  /// Вид на закат и море — единственный «тёплый» акцент.
  static const sunset = Color(0xFFF27A1A);
  static const sunsetTint = Color(0xFFFCECD9);
}

const _family = 'PTRootUI';

TextStyle sans({
  double size = 15,
  FontWeight weight = FontWeight.w400,
  Color color = Palette.ink,
  double height = 1.35,
  double letterSpacing = 0,
}) => TextStyle(
  fontFamily: _family,
  fontSize: size,
  fontWeight: weight,
  color: color,
  height: height,
  letterSpacing: letterSpacing,
);

/// Числа и единицы: тот же шрифт, моноширинные цифры, чтобы колонки не прыгали.
TextStyle numeric({
  double size = 15,
  FontWeight weight = FontWeight.w500,
  Color color = Palette.ink,
}) => sans(
  size: size,
  weight: weight,
  color: color,
).copyWith(fontFeatures: const [FontFeature.tabularFigures()]);

abstract final class Radii {
  static const s = BorderRadius.all(Radius.circular(10));
  static const m = BorderRadius.all(Radius.circular(16));
  static const l = BorderRadius.all(Radius.circular(20));
}

/// Единственная тень приложения: белые карточки чуть приподняты над бумагой.
const softShadow = [BoxShadow(color: Color(0x14000000), blurRadius: 14, offset: Offset(0, 2))];

const radius = Radii.s;
const lineSide = BorderSide(color: Palette.line);

TextTheme _textTheme() => TextTheme(
  headlineMedium: sans(size: 30, weight: FontWeight.w700, height: 1.2, letterSpacing: -0.5),
  headlineSmall: sans(size: 22, weight: FontWeight.w700, height: 1.25, letterSpacing: -0.3),
  titleLarge: sans(size: 19, weight: FontWeight.w700),
  titleMedium: sans(size: 17, weight: FontWeight.w700),
  titleSmall: sans(size: 15, weight: FontWeight.w700),
  bodyLarge: sans(size: 16),
  bodyMedium: sans(),
  bodySmall: sans(size: 13, color: Palette.ink2),
  labelLarge: sans(weight: FontWeight.w500),
  labelMedium: sans(size: 13, weight: FontWeight.w500),
  labelSmall: sans(size: 12, weight: FontWeight.w500, color: Palette.ink2),
);

ButtonStyle _button({Color? bg, Color? fg, BorderSide? side}) => ButtonStyle(
  minimumSize: const WidgetStatePropertyAll(Size(44, 44)),
  padding: const WidgetStatePropertyAll(EdgeInsets.symmetric(horizontal: 18, vertical: 12)),
  shape: const WidgetStatePropertyAll(RoundedRectangleBorder(borderRadius: Radii.m)),
  elevation: const WidgetStatePropertyAll(0),
  side: side == null ? null : WidgetStatePropertyAll(side),
  backgroundColor: bg == null
      ? null
      : WidgetStateProperty.resolveWith(
          (s) => s.contains(WidgetState.disabled)
              ? Palette.line
              : s.contains(WidgetState.hovered) || s.contains(WidgetState.pressed)
              ? Palette.blueDark
              : bg,
        ),
  foregroundColor: fg == null
      ? null
      : WidgetStateProperty.resolveWith(
          (s) => s.contains(WidgetState.disabled) ? Palette.ink3 : fg,
        ),
  textStyle: WidgetStatePropertyAll(sans(weight: FontWeight.w500)),
);

InputDecorationTheme _inputs() => InputDecorationTheme(
  filled: true,
  fillColor: Palette.surface,
  hintStyle: sans(color: Palette.ink3),
  contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
  border: const OutlineInputBorder(borderRadius: Radii.m, borderSide: lineSide),
  enabledBorder: const OutlineInputBorder(borderRadius: Radii.m, borderSide: lineSide),
  focusedBorder: const OutlineInputBorder(
    borderRadius: Radii.m,
    borderSide: BorderSide(color: Palette.blue, width: 2),
  ),
);

const _scheme = ColorScheme.light(
  primary: Palette.blue,
  primaryContainer: Palette.blueTint,
  onPrimaryContainer: Palette.blueDark,
  secondary: Palette.green,
  onSecondary: Palette.ink,
  secondaryContainer: Palette.greenTint,
  onSecondaryContainer: Palette.ink,
  tertiary: Palette.sunset,
  error: Palette.red,
  surface: Palette.surface,
  onSurface: Palette.ink,
  onSurfaceVariant: Palette.ink2,
  surfaceContainerLowest: Palette.surface,
  surfaceContainerLow: Palette.page,
  surfaceContainer: Palette.page,
  surfaceContainerHigh: Palette.line,
  outline: Palette.ink3,
  outlineVariant: Palette.line,
);

ThemeData buildTheme() => _overlays(_base());

ThemeData _base() {
  final text = _textTheme();
  return ThemeData(
    useMaterial3: true,
    colorScheme: _scheme,
    scaffoldBackgroundColor: Palette.page,
    fontFamily: _family,
    textTheme: text,
    iconTheme: const IconThemeData(color: Palette.ink2, size: 20),
    dividerTheme: const DividerThemeData(color: Palette.line, space: 1, thickness: 1),
    appBarTheme: AppBarTheme(
      backgroundColor: Palette.surface,
      foregroundColor: Palette.ink,
      elevation: 0,
      scrolledUnderElevation: 0,
      titleTextStyle: text.titleMedium,
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: _button(bg: Palette.blue, fg: Colors.white),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: _button(
        fg: Palette.blue,
        side: const BorderSide(color: Palette.blue),
      ),
    ),
    textButtonTheme: TextButtonThemeData(style: _button(fg: Palette.blue)),
    iconButtonTheme: const IconButtonThemeData(
      style: ButtonStyle(minimumSize: WidgetStatePropertyAll(Size(44, 44))),
    ),
    inputDecorationTheme: _inputs(),
    focusColor: Palette.blue.withValues(alpha: 0.12),
    materialTapTargetSize: MaterialTapTargetSize.padded,
    visualDensity: VisualDensity.standard,
  );
}

/// Темы компонентов Material 3 (чипы, навигация, вкладки, подсказки, шторка).
ThemeData _overlays(ThemeData t) => t.copyWith(
  cardTheme: const CardThemeData(
    color: Palette.surface,
    elevation: 0,
    margin: EdgeInsets.zero,
    shape: RoundedRectangleBorder(borderRadius: Radii.m),
    clipBehavior: Clip.antiAlias,
  ),
  chipTheme: ChipThemeData(
    backgroundColor: Palette.surface,
    selectedColor: Palette.blueTint,
    side: const BorderSide(color: Palette.line),
    shape: const RoundedRectangleBorder(borderRadius: Radii.m),
    labelStyle: sans(size: 14, weight: FontWeight.w500),
    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
    iconTheme: const IconThemeData(color: Palette.blue, size: 18),
    showCheckmark: false,
  ),
  navigationBarTheme: NavigationBarThemeData(
    backgroundColor: Palette.surface,
    indicatorColor: Palette.greenTint,
    height: 64,
    labelTextStyle: WidgetStatePropertyAll(sans(size: 12, weight: FontWeight.w500)),
  ),
  tabBarTheme: TabBarThemeData(
    labelColor: Palette.ink,
    unselectedLabelColor: Palette.ink2,
    indicatorColor: Palette.blue,
    dividerColor: Palette.line,
    labelStyle: sans(weight: FontWeight.w700),
    unselectedLabelStyle: sans(weight: FontWeight.w500),
  ),
  expansionTileTheme: const ExpansionTileThemeData(
    shape: Border(),
    collapsedShape: Border(),
    tilePadding: EdgeInsets.symmetric(horizontal: 16),
    iconColor: Palette.ink2,
    collapsedIconColor: Palette.ink3,
  ),
  tooltipTheme: TooltipThemeData(
    decoration: const BoxDecoration(color: Palette.ink, borderRadius: Radii.s),
    textStyle: sans(size: 13, color: Colors.white),
    waitDuration: const Duration(milliseconds: 300),
  ),
  snackBarTheme: SnackBarThemeData(
    backgroundColor: Palette.ink,
    contentTextStyle: sans(color: Colors.white),
    behavior: SnackBarBehavior.floating,
    shape: const RoundedRectangleBorder(borderRadius: Radii.m),
  ),
  bottomSheetTheme: const BottomSheetThemeData(
    backgroundColor: Palette.surface,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(16))),
  ),
  // Тонкий ползунок: показывает позицию, а не лежит толстой полосой поверх контента; толще — под курсором.
  scrollbarTheme: ScrollbarThemeData(
    thickness: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.hovered) ? 8 : 4),
    radius: const Radius.circular(4),
    thumbColor: WidgetStatePropertyAll(Palette.ink3.withValues(alpha: 0.6)),
    minThumbLength: 40,
  ),
  progressIndicatorTheme: const ProgressIndicatorThemeData(
    color: Palette.blue,
    linearTrackColor: Palette.line,
  ),
);
