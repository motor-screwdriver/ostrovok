import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Круглая кнопка ленты: белая поверх фото (назад) или тёмная на чёрном фоне (стрелки у края).
class CircleButton extends StatelessWidget {
  const CircleButton({
    required this.icon,
    required this.tooltip,
    required this.onTap,
    this.dark = false,
    super.key,
  });

  final IconData icon;
  final String tooltip;
  final VoidCallback onTap;
  final bool dark;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: tooltip,
    child: Material(
      color: dark ? const Color(0xFF272727) : Colors.white,
      elevation: dark ? 0 : 2, // белая висит над фото — тень отделяет от светлых кадров
      shape: const CircleBorder(),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: SizedBox.square(
          dimension: dark ? 52 : 44,
          child: Icon(icon, size: 24, color: dark ? Colors.white : Palette.ink2),
        ),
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

/// Белая плашка «2/5» поверх фото: номер слайда, в подсказке — автор снимка.
class SlidePill extends StatelessWidget {
  const SlidePill({required this.index, required this.total, this.tooltip, super.key});

  final int index;
  final int total;
  final String? tooltip;

  @override
  Widget build(BuildContext context) {
    final pill = Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: const BoxDecoration(color: Colors.white, borderRadius: Radii.s),
      child: Text('${index + 1}/$total', style: numeric(size: 12, weight: FontWeight.w700)),
    );
    return tooltip == null ? pill : Tooltip(message: tooltip, child: pill);
  }
}

/// Полоски прогресса как в сторис: текущий слайд белый.
class SlideBars extends StatelessWidget {
  const SlideBars({required this.index, required this.total, super.key});

  final int index;
  final int total;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      for (var i = 0; i < total; i++)
        Expanded(
          child: Container(
            height: 3,
            margin: const EdgeInsets.symmetric(horizontal: 2),
            decoration: BoxDecoration(
              color: i == index ? Colors.white : Colors.white30,
              borderRadius: Radii.s,
            ),
          ),
        ),
    ],
  );
}

class SilentBadge extends StatelessWidget {
  const SilentBadge({super.key});

  @override
  Widget build(BuildContext context) => Tooltip(
    message: 'Видео без звука',
    child: Container(
      padding: const EdgeInsets.all(8),
      decoration: const BoxDecoration(color: Colors.white, shape: BoxShape.circle),
      child: const Icon(Icons.volume_off_rounded, size: 18, color: Palette.ink2),
    ),
  );
}
