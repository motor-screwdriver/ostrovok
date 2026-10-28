import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/search/attention_pills.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/features/search/result_title.dart';
import 'package:odin_app/features/search/rooms_line.dart';
import 'package:odin_app/features/search/scenario_parts.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_target.dart';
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
    this.contrast,
    this.tour = false,
  });

  final SearchResult result;
  final int index;

  /// Первая карточка выдачи: её «Сравнить» показывает гайд.
  final bool tour;

  /// Подписывать плашки юнитом («западный фасад, с 5-го этажа»), когда запрос с этажом/стороной.
  final bool showUnit;
  final int unmappedCount;

  /// Чем этот результат хуже №1 («Почему не №1: …»); null — у первого результата.
  final List<String>? contrast;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = result.hotel;
    final focused = ref.watch(focusedHotelProvider) == hotel.id;
    return LayoutBuilder(
      builder: (context, c) {
        final narrow = c.maxWidth < 480;
        return Material(
          color: Palette.surface,
          clipBehavior: Clip.antiAlias,
          elevation: focused ? 3 : 1,
          shadowColor: const Color(0x1F000000),
          surfaceTintColor: Colors.transparent,
          shape: RoundedRectangleBorder(
            borderRadius: Radii.m,
            side: focused ? const BorderSide(color: Palette.blue, width: 2) : BorderSide.none,
          ),
          child: InkWell(
            onTap: () => context.go('/hotel/${hotel.id}'),
            onHover: (h) => ref.read(focusedHotelProvider.notifier).focus(h ? hotel.id : null),
            child: Padding(padding: const EdgeInsets.all(12), child: narrow ? _narrow() : _wide()),
          ),
        );
      },
    );
  }

  /// Телефон: фото и заголовок в первой строке, плашки и объяснение ниже на всю ширину карточки —
  /// иначе они сжимаются в столбик по слову справа от фото.
  Widget _narrow() => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          HotelPhoto(url: result.hotel.photoUrl, width: 88, height: 88),
          const SizedBox(width: 12),
          Expanded(child: _body(part: _Part.head)),
        ],
      ),
      const SizedBox(height: 10),
      _body(part: _Part.details),
    ],
  );

  Widget _wide() => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      HotelPhoto(url: result.hotel.photoUrl, width: 132, height: 132),
      const SizedBox(width: 12),
      Expanded(child: _body()),
    ],
  );

  Widget _body({_Part? part}) => _Body(
    result: result,
    index: index,
    matches: result.matches.toList(),
    showUnit: showUnit,
    unmappedCount: unmappedCount,
    contrast: contrast,
    part: part,
    tour: tour,
  );
}

/// Часть тела карточки: заголовок (название, оценка, «совпадает N из M») или подробности; null — всё.
enum _Part { head, details }

class _Body extends ConsumerWidget {
  const _Body({
    required this.result,
    required this.index,
    required this.matches,
    required this.showUnit,
    required this.unmappedCount,
    this.contrast,
    this.part,
    this.tour = false,
  });

  final _Part? part;
  final bool tour;
  final SearchResult result;
  final int index;
  final List<FeatureMatch> matches;
  final bool showUnit;

  final int unmappedCount;
  final List<String>? contrast;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final hotel = result.hotel;
    final selected = ref.watch(compareSelectionProvider).contains(hotel.id);
    final Widget toggle = _CompareToggle(
      selected: selected,
      onToggle: () => _toggle(context, ref, hotel.id),
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (part != _Part.details) ..._head(context),
        if (part != _Part.head)
          ..._details(context, hotel, tour ? TourTarget(id: 'compare', child: toggle) : toggle),
      ],
    );
  }

  List<Widget> _head(BuildContext context) => [
    Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: ResultTitle(hotel: result.hotel, index: index),
        ),
        const SizedBox(width: 8),
        if (matches.isNotEmpty || unmappedCount > 0) _score(),
      ],
    ),
    const SizedBox(height: 8),
    if (result.totalConditions != null) _conditionsLine(context),
  ];

  List<Widget> _details(BuildContext context, HotelSummary hotel, Widget toggle) => [
    if (result.rooms != null) RoomsLine(rooms: result.rooms!),
    if (contrast != null && contrast!.isNotEmpty)
      Padding(padding: const EdgeInsets.only(top: 4), child: ContrastLine(contrast!)),
    CardPills(hotelId: hotel.id, matches: pillMatches(result.matches), showUnit: showUnit),
    AttentionPills(hotelId: hotel.id, warnings: result.attention?.toList() ?? const []),
    ScenarioRows(matches: matches),
    const SizedBox(height: 8),
    Row(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        Expanded(child: _explanation(context)),
        toggle,
      ],
    ),
  ];

  Widget _conditionsLine(BuildContext context) => Text(
    'Совпадает ${result.matchedCount ?? 0} из ${result.totalConditions} условий',
    style: Theme.of(context).textTheme.bodySmall,
  );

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
