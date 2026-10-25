import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/reel_actions.dart';
import 'package:odin_app/features/reels/reel_media.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/features/search/result_card.dart' show firstSentence;
import 'package:odin_app/features/search/search_providers.dart';

/// Один рилс — медиа на весь экран, поверх снизу подпись как у шортсов (название,
/// совпавшие признаки, объяснение), справа панель действий: лайк, агент, шеринг.
class ReelPage extends ConsumerWidget {
  const ReelPage({
    required this.reel,
    required this.index,
    required this.total,
    required this.active,
    required this.showUnit,
    required this.onOpenDetails,
    required this.liked,
    required this.onLike,
    required this.onDoubleLike,
    required this.onComment,
    required this.onShare,
    super.key,
  });

  final Reel reel;

  /// Позиция в ленте, с единицы.
  final int index;
  final int total;

  /// Страница видна: у видимого рилса играет видео и показана панель действий.
  final bool active;

  /// Подписывать плашки юнитом («западный фасад, с 5-го этажа»), когда запрос с этажом/стороной.
  final bool showUnit;

  /// Нажатие на название отеля: справка по запросу (панель на вебе, шторка на мобилке).
  final VoidCallback onOpenDetails;

  /// Лайк: кнопка сердца переключает, двойной тап по медиа — только ставит. Пока без бекенда.
  final bool liked;
  final VoidCallback onLike;
  final VoidCallback onDoubleLike;

  /// «Комментарий» открывает окно агента по отелю; шеринг — ключевое действие ленты.
  final VoidCallback onComment;
  final VoidCallback onShare;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = reel.hotel;
    return Semantics(
      label: 'Отель $index из $total: ${hotel.name}',
      child: Stack(
        fit: StackFit.expand,
        children: [
          ReelMedia(videoUrl: reel.videoUrl, photos: reel.photos, active: active, onDoubleTapLike: onDoubleLike),
          const _Scrim(),
          Positioned(left: 0, right: 0, bottom: 0, child: _caption(hotel)),
          if (active)
            Positioned(
              right: 8,
              bottom: 24,
              child: ReelActions(liked: liked, onLike: onLike, onAsk: onComment, onShare: onShare),
            ),
        ],
      ),
    );
  }

  /// Подпись поверх фото: плашки признаков, название с баллом, объяснение и сравнение.
  /// Справа оставляем место под панель действий — текст под кнопки не заворачиваем.
  Widget _caption(HotelSummary hotel) => SafeArea(
    top: false,
    minimum: const EdgeInsets.fromLTRB(16, 0, 84, 14),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        CardPills(hotelId: hotel.id, matches: pillMatches(reel.matches), showUnit: showUnit),
        const SizedBox(height: 8),
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(child: _Title(hotel: hotel, onOpenDetails: onOpenDetails)),
            if (reel.matches.isNotEmpty) ...[
              const SizedBox(width: 8),
              ScoreBox(matches: distinctMatches(reel.matches)),
            ],
          ],
        ),
        const SizedBox(height: 6),
        Row(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Expanded(child: _Explanation(reel: reel)),
            const SizedBox(width: 8),
            _Compare(hotelId: hotel.id),
          ],
        ),
      ],
    ),
  );
}

/// Затемнение снизу: белый текст на фото читается — приём шортсов, не декорация.
/// IgnorePointer обязателен: DecoratedBox перехватывает тапы и свайпы у медиа под ним.
class _Scrim extends StatelessWidget {
  const _Scrim();

  @override
  Widget build(BuildContext context) => const IgnorePointer(
    child: DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.bottomCenter,
          end: Alignment(0, -0.7),
          colors: [Color(0xE6111111), Color(0x00111111)],
        ),
      ),
    ),
  );
}

class _Title extends StatelessWidget {
  const _Title({required this.hotel, required this.onOpenDetails});

  final HotelSummary hotel;
  final VoidCallback onOpenDetails;

  @override
  Widget build(BuildContext context) {
    final stars = hotel.stars?.round() ?? 0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Semantics(
          header: true,
          link: true,
          button: true,
          label: 'Подробнее об отеле по запросу',
          child: Tooltip(
            message: 'Подробнее об отеле по запросу',
            child: InkWell(
              onTap: onOpenDetails,
              child: Text(
                hotel.name,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(color: Colors.white, fontWeight: FontWeight.w700),
              ),
            ),
          ),
        ),
        const SizedBox(height: 4),
        Wrap(
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 8,
          children: [
            if (stars > 0)
              Row(mainAxisSize: MainAxisSize.min, children: [
                for (var i = 0; i < stars; i++)
                  const Icon(Icons.star_rounded, size: 16, color: Palette.amber),
              ]),
            if (hotel.district != null)
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.location_on_rounded, size: 16, color: Colors.white70),
                  const SizedBox(width: 2),
                  Text(
                    hotel.district!,
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Colors.white70),
                  ),
                ],
              ),
          ],
        ),
      ],
    );
  }
}

/// Нажатие на объяснение ведёт к наблюдениям первого предложения, как в карточке списка.
class _Explanation extends StatelessWidget {
  const _Explanation({required this.reel});

  final Reel reel;

  @override
  Widget build(BuildContext context) {
    final sentences = reel.explanation.sentences;
    final ids = sentences.isEmpty ? const <String>[] : sentences.first.observationIds;
    return Tooltip(
      message: 'К странице отеля с доказательствами',
      child: InkWell(
        borderRadius: Radii.s,
        onTap: () => context.go(hotelLink(reel.hotel.id, ids)),
        child: Text(
          firstSentence(reel.explanation.text),
          maxLines: 3,
          overflow: TextOverflow.ellipsis,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Colors.white70),
        ),
      ),
    );
  }
}

class _Compare extends ConsumerWidget {
  const _Compare({required this.hotelId});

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
      avatar: const Icon(Icons.compare_arrows_rounded),
      label: const Text('Сравнить'),
      tooltip: selected ? 'Убрать из сравнения' : 'Добавить к сравнению',
      visualDensity: VisualDensity.compact,
      side: selected ? const BorderSide(color: Palette.blue) : null,
    );
  }
}
