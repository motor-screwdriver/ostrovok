import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';

/// «Как смотреть» (доска сценариев): список карточек или свайп-лента (рилсы).
/// Переключение — переход между `/` и `/reels` с тем же запросом.
class ViewSwitch extends StatelessWidget {
  const ViewSwitch({required this.reels, required this.query, super.key});

  /// true — выбрана лента.
  final bool reels;

  /// Текущий запрос: сохраняется при переключении вида.
  final String? query;

  @override
  Widget build(BuildContext context) {
    final target = reels ? '/?q=' : '/reels?q=';
    return Semantics(
      label: 'Как смотреть: список или лента',
      child: SegmentedButton<bool>(
        segments: const [
          ButtonSegment(value: false, icon: Icon(Icons.view_list_rounded), label: Text('Список')),
          ButtonSegment(
            value: true,
            icon: Icon(Icons.slow_motion_video_rounded),
            label: Text('Лента'),
          ),
        ],
        selected: {reels},
        onSelectionChanged: (s) {
          final q = query;
          context.go(
            q == null || q.isEmpty ? (reels ? '/' : '/reels') : '$target${Uri.encodeComponent(q)}',
          );
        },
        showSelectedIcon: false,
        // белый фон невыбранного: на тёмной ленте подпись «Список» иначе не видна
        style: SegmentedButton.styleFrom(
          backgroundColor: Palette.surface,
          visualDensity: VisualDensity.compact,
          textStyle: sans(size: 14, weight: FontWeight.w500),
        ),
      ),
    );
  }
}
