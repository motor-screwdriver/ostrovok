import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/search/attention_pills.dart';
import 'package:odin_app/features/search/card_pills.dart';

/// Подпись поверх кадра, как у шортсов: название со звёздами и районом, одна строка плашек
/// совпавших условий (листается вбок, не растёт вверх по кадру) и первое предложение объяснения.
class ReelCaption extends StatelessWidget {
  const ReelCaption({
    required this.reel,
    required this.showUnit,
    required this.onOpenDetails,
    super.key,
  });

  final Reel reel;
  final bool showUnit;
  final VoidCallback onOpenDetails;

  @override
  Widget build(BuildContext context) {
    final hotel = reel.hotel;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: _Title(hotel: hotel, onOpenDetails: onOpenDetails),
            ),
            if (reel.matches.isNotEmpty) ...[
              const SizedBox(width: 8),
              ScoreBox(
                matches: distinctMatches(reel.matches),
                matchedCount: reel.matchedCount,
                totalConditions: reel.totalConditions,
              ),
            ],
          ],
        ),
        const SizedBox(height: 10),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: [
              if (reel.attention?.isNotEmpty ?? false) ...[
                AttentionPills(hotelId: hotel.id, warnings: reel.attention!.toList()),
                const SizedBox(width: 8),
              ],
              CardPills(hotelId: hotel.id, matches: pillMatches(reel.matches), showUnit: showUnit),
            ],
          ),
        ),
        const SizedBox(height: 8),
        _Explanation(reel: reel),
      ],
    );
  }
}

class _Title extends StatelessWidget {
  const _Title({required this.hotel, required this.onOpenDetails});

  final HotelSummary hotel;
  final VoidCallback onOpenDetails;

  @override
  Widget build(BuildContext context) => Semantics(
    header: true,
    button: true,
    label: '${hotel.name}. Подробнее об отеле по запросу',
    excludeSemantics: true,
    child: Tooltip(
      message: 'Подробнее об отеле по запросу',
      child: InkWell(
        borderRadius: Radii.s,
        onTap: onOpenDetails,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              hotel.name,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: sans(size: 18, weight: FontWeight.w700, color: Colors.white, height: 1.2),
            ),
            const SizedBox(height: 4),
            _meta(),
          ],
        ),
      ),
    ),
  );

  /// Звёзды и район под названием.
  Widget _meta() {
    final stars = hotel.stars?.round() ?? 0;
    return Row(
      children: [
        for (var i = 0; i < stars; i++)
          const Icon(Icons.star_rounded, size: 15, color: Palette.sunset),
        if (stars > 0 && hotel.district != null) const SizedBox(width: 8),
        if (hotel.district != null)
          Flexible(
            child: Text(
              hotel.district!,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: sans(size: 13, color: Colors.white70),
            ),
          ),
        const SizedBox(width: 6),
        const Icon(Icons.chevron_right_rounded, size: 18, color: Colors.white70),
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
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
          style: sans(size: 13, color: Colors.white.withValues(alpha: .85), height: 1.4),
        ),
      ),
    );
  }
}
