import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Хром поверх медиа рилса: панель действий справа (лайк, агент, шеринг),
/// вспыхивающее сердце двойного тапа и круглая кнопка ленты (назад к поиску).
class ReelActions extends StatelessWidget {
  const ReelActions({
    required this.liked,
    required this.onLike,
    required this.onAsk,
    required this.onShare,
    super.key,
  });

  final bool liked;

  /// Кнопка сердца переключает лайк; двойной тап по медиа — только ставит.
  final VoidCallback onLike;

  /// «Комментарий» открывает окно агента по этому отелю.
  final VoidCallback onAsk;

  /// Шеринг — ключевое действие ленты.
  final VoidCallback onShare;

  @override
  Widget build(BuildContext context) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      _button(
        context,
        liked ? Icons.favorite_rounded : Icons.favorite_border_rounded,
        'Нравится',
        onLike,
        tint: liked ? Palette.red : Colors.white,
      ),
      _button(context, Icons.chat_bubble_rounded, 'Комментарий', onAsk),
      _button(context, Icons.ios_share_rounded, 'Поделиться', onShare),
    ],
  );

  Widget _button(BuildContext context, IconData icon, String label, VoidCallback onTap, {Color? tint}) => Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: Tooltip(
      message: label,
      child: Semantics(
        button: true,
        label: label,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Material(
              // молочный круг читается и на светлом фото, и на тёмном видео
              color: Colors.white24,
              shape: const CircleBorder(),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: onTap,
                child: Padding(
                  padding: const EdgeInsets.all(11),
                  child: Icon(icon, size: 26, color: tint ?? Colors.white),
                ),
              ),
            ),
            const SizedBox(height: 4),
            Text(label, style: Theme.of(context).textTheme.labelSmall?.copyWith(color: Colors.white)),
          ],
        ),
      ),
    ),
  );
}

/// Вспыхнувшее сердце двойного тапа: взлетает и тает; указатели не ловит, медиа не мешает.
class HeartPop extends StatelessWidget {
  const HeartPop({super.key});

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
    // t: 0→1; сердце вырастает с отскоком и растворяется на последней трети
    tween: Tween(begin: 0, end: 1),
    duration: const Duration(milliseconds: 900),
    builder: (_, t, _) => IgnorePointer(
      child: Center(
        child: Opacity(
          opacity: t < .6 ? 1 : (1 - t) / .4,
          child: Transform.scale(
            scale: .4 + Curves.elasticOut.transform(t) * .9,
            child: const Icon(
              Icons.favorite_rounded,
              color: Palette.red,
              size: 104,
              shadows: [Shadow(color: Colors.black45, blurRadius: 30)],
            ),
          ),
        ),
      ),
    ),
  );
}

/// Круглая кнопка на тёмном фоне ленты (назад к результатам поиска).
class CircleIconButton extends StatelessWidget {
  const CircleIconButton({required this.icon, required this.tooltip, required this.onTap, super.key});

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
