import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Ширина, с которой лента — плеер 9:16 по центру, а действия справа от него (YouTube Shorts в вебе).
/// Уже — рилс на весь экран, действия поверх кадра (Shorts в приложении).
const shortsFramed = 720.0;

/// Колонка действий рилса: лайк, вопрос агенту, сравнение, шеринг.
/// [framed] — снаружи плеера на тёмном фоне (сплошные круги); иначе поверх кадра (полупрозрачные).
class ReelActions extends ConsumerWidget {
  const ReelActions({
    required this.hotelId,
    required this.liked,
    required this.onLike,
    required this.onAsk,
    required this.onShare,
    this.framed = false,
    super.key,
  });

  final String hotelId;
  final bool liked;

  /// Кнопка сердца переключает лайк; двойной тап по медиа — только ставит.
  final VoidCallback onLike;

  /// «Спросить» открывает окно агента по этому отелю.
  final VoidCallback onAsk;

  /// Шеринг — ключевое действие ленты.
  final VoidCallback onShare;
  final bool framed;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final compared = ref.watch(compareSelectionProvider).contains(hotelId);
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        _button(
          context,
          liked ? Icons.favorite_rounded : Icons.favorite_border_rounded,
          'Нравится',
          onLike,
          tint: liked ? Palette.red : null,
        ),
        _button(context, Icons.forum_rounded, 'Спросить', onAsk),
        _button(
          context,
          compared ? Icons.check_rounded : Icons.compare_arrows_rounded,
          compared ? 'В сравнении' : 'Сравнить',
          () => _toggleCompare(context, ref),
          tint: compared ? Palette.green : null,
        ),
        _button(context, Icons.reply_rounded, 'Поделиться', onShare, mirror: true),
      ],
    );
  }

  void _toggleCompare(BuildContext context, WidgetRef ref) {
    if (ref.read(compareSelectionProvider.notifier).toggle(hotelId)) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(const SnackBar(content: Text('Сравнивать можно не больше трёх отелей.')));
  }

  Widget _button(
    BuildContext context,
    IconData icon,
    String label,
    VoidCallback onTap, {
    Color? tint,
    bool mirror = false,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 16),
    child: Tooltip(
      message: label,
      child: Semantics(
        button: true,
        label: label,
        excludeSemantics: true,
        child: InkWell(
          onTap: onTap,
          customBorder: const CircleBorder(),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              DecoratedBox(
                // снаружи — сплошной круг на тёмном фоне; поверх кадра — молочный, читается на любом фото
                decoration: BoxDecoration(
                  color: framed ? const Color(0xFF272727) : const Color(0x33FFFFFF),
                  shape: BoxShape.circle,
                ),
                child: SizedBox.square(
                  dimension: framed ? 48 : 44,
                  child: Transform.flip(
                    flipX: mirror, // «ответить» зеркально — стрелка «поделиться», как в Shorts
                    child: Icon(icon, size: 24, color: tint ?? Colors.white),
                  ),
                ),
              ),
              const SizedBox(height: 4),
              Text(
                label,
                style: sans(size: 12, weight: FontWeight.w500, color: Colors.white),
              ),
            ],
          ),
        ),
      ),
    ),
  );
}

/// Вспыхнувшее сердце двойного тапа: вырастает и тает; указатели не ловит, медиа не мешает.
class HeartPop extends StatelessWidget {
  const HeartPop({super.key});

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
    // t: 0→1; сердце вырастает (ease-out) и растворяется на последней трети
    tween: Tween(begin: 0, end: 1),
    duration: const Duration(milliseconds: 800),
    builder: (_, t, _) => IgnorePointer(
      child: Center(
        child: Opacity(
          opacity: t < .6 ? 1 : (1 - t) / .4,
          child: Transform.scale(
            scale: .5 + Curves.easeOutQuart.transform(t.clamp(0, .5) * 2) * .7,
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
