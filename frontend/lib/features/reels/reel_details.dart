import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/hotel/summary_strip.dart';
import 'package:odin_app/features/reels/photo_carousel.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/widgets/states.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Выпадающая справка по отелю из рилса: что нашлось по запросу (статусы и значения),
/// «Главное» об отеле из его карточки, фото и полное объяснение; внизу — переход к отелю.
/// На вебе живёт в панели справа от ленты, на мобилке — в шторке снизу.
class ReelDetails extends ConsumerWidget {
  const ReelDetails({required this.reel, this.onClose, super.key});

  final Reel reel;

  /// Крестик: есть только у боковой панели, у шторки есть ручка.
  final VoidCallback? onClose;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final detail = ref.watch(hotelProvider(reel.hotel.id));
    return Material(
      color: Palette.page,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _header(context),
          Expanded(
            child: ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
              children: [
                _photos(),
                _section(context, 'По вашему запросу', Icons.manage_search_rounded),
                for (final m in pillMatches(reel.matches)) ...[
                  _MatchRow(m),
                  const SizedBox(height: 12),
                ],
                detail.maybeWhen(
                  data: (d) => Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: SummaryStrip(features: d.features.toList()),
                  ),
                  orElse: () => const Skeleton(lines: 2),
                ),
                _section(context, 'Почему этот отель', Icons.auto_awesome_rounded),
                Text(reel.explanation.text, style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
          ),
          _footer(context),
        ],
      ),
    );
  }

  /// Шапка: название крупно, адрес, звёзды; крестик закрывает панель.
  Widget _header(BuildContext context) {
    final hotel = reel.hotel;
    return Material(
      color: Palette.surface,
      child: Padding(
        padding: EdgeInsets.fromLTRB(
          20,
          onClose == null ? 0 : 16,
          8,
          16,
        ), // у шторки сверху уже ручка
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    hotel.name,
                    style: Theme.of(
                      context,
                    ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 6),
                  _subtitle(context),
                ],
              ),
            ),
            if (onClose != null)
              IconButton(
                tooltip: 'Закрыть',
                onPressed: onClose,
                icon: const Icon(Icons.close_rounded, size: 22, color: Palette.ink2),
              ),
          ],
        ),
      ),
    );
  }

  /// Звёзды и адрес под названием.
  Widget _subtitle(BuildContext context) {
    final stars = reel.hotel.stars?.round() ?? 0;
    final address = reel.hotel.address;
    return Wrap(
      crossAxisAlignment: WrapCrossAlignment.center,
      spacing: 10,
      children: [
        for (var i = 0; i < stars; i++)
          const Icon(Icons.star_rounded, size: 18, color: Palette.amber),
        if (address != null) Text(address, style: Theme.of(context).textTheme.bodySmall),
      ],
    );
  }

  /// Фото отеля каруселью: свайп по горизонтали, счётчик снизу; пусто — не показываем.
  Widget _photos() {
    if (reel.photos.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: PhotoCarousel(photos: reel.photos),
    );
  }

  Widget _section(BuildContext context, String title, IconData icon) => Padding(
    padding: const EdgeInsets.only(top: 8, bottom: 12),
    child: Row(
      children: [
        Icon(icon, size: 20, color: Palette.blue),
        const SizedBox(width: 8),
        Text(title, style: Theme.of(context).textTheme.titleSmall),
      ],
    ),
  );

  Widget _footer(BuildContext context) => Padding(
    padding: const EdgeInsets.all(16),
    child: SizedBox(
      width: double.infinity,
      child: FilledButton.tonalIcon(
        onPressed: () => context.go('/hotel/${reel.hotel.id}'),
        icon: const Icon(Icons.hotel_rounded),
        label: const Text('Всё об отеле'),
      ),
    ),
  );
}

/// Признак из запроса: статус, значение крупно и где оно измерено («западный фасад, с 5-го этажа»).
class _MatchRow extends StatelessWidget {
  const _MatchRow(this.m);
  final FeatureMatch m;

  @override
  Widget build(BuildContext context) {
    final value = formatValue(m.value, unit: m.unit, code: m.featureCode);
    final where = m.unitLabel;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        StatusMark(MatchStatus.parse(m.status.name), size: 26),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(m.title, style: Theme.of(context).textTheme.titleMedium),
              if (value.isNotEmpty)
                Text(
                  value,
                  style: Theme.of(
                    context,
                  ).textTheme.bodyLarge?.copyWith(fontWeight: FontWeight.w600),
                ),
              if (where != null) Text(where, style: Theme.of(context).textTheme.bodySmall),
            ],
          ),
        ),
      ],
    );
  }
}
