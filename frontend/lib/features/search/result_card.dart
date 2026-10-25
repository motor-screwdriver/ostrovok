import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/widgets/hotel_photo.dart';

/// Карточка выдачи: фото, название, оценка совпадения, 3–4 плашки признаков, одна строка объяснения.
/// Нажатие в любом месте открывает отель; наведение подсвечивает метку на карте.
class ResultCard extends ConsumerWidget {
  const ResultCard({
    required this.result,
    required this.index,
    super.key,
    this.showUnit = false,
    this.unmappedCount = 0,
  });

  final SearchResult result;
  final int index;

  /// Подписывать плашки юнитом («западный фасад, с 5-го этажа»), когда запрос с этажом/стороной.
  final bool showUnit;
  final int unmappedCount;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = result.hotel;
    final focused = ref.watch(focusedHotelProvider) == hotel.id;
    return LayoutBuilder(
      builder: (context, c) {
        final photo = c.maxWidth < 480 ? 96.0 : 132.0;
        return Material(
          color: Palette.surface,
          clipBehavior: Clip.antiAlias,
          shape: RoundedRectangleBorder(
            borderRadius: Radii.m,
            side: focused ? const BorderSide(color: Palette.blue, width: 2) : BorderSide.none,
          ),
          child: InkWell(
            onTap: () => context.go('/hotel/${hotel.id}'),
            onHover: (h) => ref.read(focusedHotelProvider.notifier).focus(h ? hotel.id : null),
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  HotelPhoto(url: hotel.photoUrl, width: photo, height: photo),
                  const SizedBox(width: 12),
                  Expanded(child: _body(c.maxWidth)),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _body(double width) => _Body(
    result: result,
    index: index,
    matches: result.matches.toList(),
    showUnit: showUnit,
    inline: width >= 480,
    unmappedCount: unmappedCount,
  );
}

class _Body extends ConsumerWidget {
  const _Body({
    required this.result,
    required this.index,
    required this.matches,
    required this.showUnit,
    required this.inline,
    required this.unmappedCount,
  });

  final SearchResult result;
  final int index;
  final List<FeatureMatch> matches;
  final bool showUnit;

  /// Кнопка «Сравнить» в одной строке с объяснением (иначе под ним).
  final bool inline;
  final int unmappedCount;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = result.hotel;
    final selected = ref.watch(compareSelectionProvider).contains(hotel.id);
    final toggle = _CompareToggle(
      selected: selected,
      onToggle: () => _toggle(context, ref, hotel.id),
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: _Title(hotel: hotel, index: index),
            ),
            const SizedBox(width: 8),
            if (matches.isNotEmpty || unmappedCount > 0) _score(),
          ],
        ),
        const SizedBox(height: 8),
        if (result.totalConditions != null)
          Text(
            'Совпадает ${result.matchedCount ?? 0} из ${result.totalConditions} условий',
            style: Theme.of(context).textTheme.bodySmall,
          ),
        CardPills(hotelId: hotel.id, matches: pillMatches(result.matches), showUnit: showUnit),
        const SizedBox(height: 8),
        Row(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Expanded(child: _explanation(context)),
            if (inline) toggle,
          ],
        ),
        if (!inline) Align(alignment: Alignment.centerRight, child: toggle),
      ],
    );
  }

  Widget _score() => ScoreBox(
    matches: matches,
    unmappedCount: unmappedCount,
    matchedCount: result.matchedCount,
    totalConditions: result.totalConditions,
  );

  Widget _explanation(BuildContext context) {
    final sentences = result.explanation.sentences;
    final ids = sentences.isEmpty ? const <String>[] : sentences.first.observationIds;
    return InkWell(
      borderRadius: Radii.s,
      onTap: () => context.go(hotelLink(result.hotel.id, ids)),
      child: Text(
        firstSentence(result.explanation.text),
        maxLines: 2,
        overflow: TextOverflow.ellipsis,
        style: Theme.of(context).textTheme.bodySmall,
      ),
    );
  }

  void _toggle(BuildContext context, WidgetRef ref, String id) {
    if (!ref.read(compareSelectionProvider.notifier).toggle(id)) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Сравнивать можно не больше трёх отелей.')));
    }
  }
}

String firstSentence(String text) {
  final m = RegExp(r'^.*?[.!?](?=\s|$)', dotAll: true).firstMatch(text.trim());
  return m?.group(0) ?? text.trim();
}

class _Title extends StatelessWidget {
  const _Title({required this.hotel, required this.index});

  final HotelSummary hotel;
  final int index;

  @override
  Widget build(BuildContext context) {
    final stars = hotel.stars?.round() ?? 0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Semantics(
          header: true,
          link: true,
          child: Text(
            '$index. ${hotel.name}',
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: Theme.of(context).textTheme.titleMedium,
          ),
        ),
        const SizedBox(height: 4),
        Wrap(
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 8,
          children: [
            if (stars > 0) _Stars(stars),
            if (hotel.district != null)
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.location_on_rounded, size: 16, color: Palette.ink3),
                  const SizedBox(width: 2),
                  Text(hotel.district!, style: Theme.of(context).textTheme.bodySmall),
                ],
              ),
          ],
        ),
      ],
    );
  }
}

class _CompareToggle extends StatelessWidget {
  const _CompareToggle({required this.selected, required this.onToggle});

  final bool selected;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) {
    return FilterChip(
      selected: selected,
      onSelected: (_) => onToggle(),
      avatar: Icon(selected ? Icons.check_rounded : Icons.add_rounded),
      showCheckmark: false,
      label: Text(selected ? 'В сравнении' : 'Сравнить'),
      tooltip: selected ? 'Убрать из сравнения' : 'Добавить к сравнению',
      visualDensity: VisualDensity.compact,
      side: selected ? const BorderSide(color: Palette.blue) : null,
    );
  }
}

class _Stars extends StatelessWidget {
  const _Stars(this.count);

  final int count;

  @override
  Widget build(BuildContext context) => Semantics(
    label: '$count звезды',
    excludeSemantics: true,
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (var i = 0; i < count; i++)
          const Icon(Icons.star_rounded, size: 16, color: Palette.amber),
      ],
    ),
  );
}
