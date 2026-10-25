import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Хром поверх медиа рилса: панель действий справа (лайк, агент, шеринг)
/// и вспыхивающее сердце двойного тапа. Круглые кнопки ленты — CircleButton в reel_controls.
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

  Widget _button(
    BuildContext context,
    IconData icon,
    String label,
    VoidCallback onTap, {
    Color? tint,
  }) => Padding(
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
            Text(
              label,
              style: Theme.of(context).textTheme.labelSmall?.copyWith(color: Colors.white),
            ),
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

/// Добавить отель рилса к сравнению (до трёх), лоток сравнения внизу ленты.
class CompareChip extends ConsumerWidget {
  const CompareChip({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final selected = ref.watch(compareSelectionProvider).contains(hotelId);
    return FilterChip(
      selected: selected,
      onSelected: (_) {
        if (!ref.read(compareSelectionProvider.notifier).toggle(hotelId)) {
          ScaffoldMessenger.of(
            context,
          ).showSnackBar(const SnackBar(content: Text('Сравнивать можно не больше трёх отелей.')));
        }
      },
      // Состояние видно словом, а не только рамкой: «Сравнить» → «В сравнении».
      avatar: Icon(selected ? Icons.check_rounded : Icons.add_rounded),
      showCheckmark: false,
      label: Text(selected ? 'В сравнении' : 'Сравнить'),
      tooltip: selected ? 'Убрать из сравнения' : 'Добавить к сравнению',
      visualDensity: VisualDensity.compact,
      side: selected ? const BorderSide(color: Palette.blue) : null,
    );
  }
}
