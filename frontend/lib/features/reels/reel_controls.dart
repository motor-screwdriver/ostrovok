import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Круглая белая кнопка поверх тёмной ленты (назад, стрелки).
class CircleButton extends StatelessWidget {
  const CircleButton({required this.icon, required this.tooltip, required this.onTap, super.key});

  final IconData icon;
  final String tooltip;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: tooltip,
    child: Material(
      color: Colors.white,
      elevation: 2, // кнопка висит над фото — тень отделяет от светлых кадров
      shape: const CircleBorder(),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: SizedBox.square(dimension: 44, child: Icon(icon, size: 22, color: Palette.ink2)),
      ),
    ),
  );
}

/// Подсказка на первом рилсе: лента листается вверх, и сколько отелей впереди.
class SwipeHint extends StatelessWidget {
  const SwipeHint({required this.more, super.key});

  final int more;

  @override
  Widget build(BuildContext context) => IgnorePointer(
    child: Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: const BoxDecoration(color: Color(0xCC111111), borderRadius: Radii.l),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.swipe_up_rounded, size: 18, color: Colors.white),
          const SizedBox(width: 6),
          Text('Листайте вверх: ещё $more', style: sans(size: 13, color: Colors.white)),
        ],
      ),
    ),
  );
}
