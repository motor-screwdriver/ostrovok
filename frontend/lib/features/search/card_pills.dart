import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/search/search_refresh.dart';
import 'package:odin_app/widgets/status_mark.dart';

const _short = {
  'sunset_view': 'закат',
  'sea_view': 'море',
  'quiet_side': 'тихо',
  'pets_allowed': 'с животными',
  'park_nearby': 'парк',
  'night_pharmacy': 'аптека 24/7',
  'wifi_speed': 'Wi-Fi',
  'ev_charging_nearby': 'зарядка',
  'pool': 'бассейн',
  'rooftop': 'крыша',
};

const _rank = {
  MatchStatus.match: 3,
  MatchStatus.conflict: 2,
  MatchStatus.unknown: 1,
  MatchStatus.mismatch: 0,
};

/// По одному совпадению на признак: все ограничения должны выполняться (два условия «с собакой» + «до 10 кг» — одно).
List<FeatureMatch> distinctMatches(Iterable<FeatureMatch> all) {
  final best = <String, FeatureMatch>{};
  for (final m in all) {
    final old = best[m.featureCode];
    if (old == null || _rank[_status(m)]! < _rank[_status(old)]!) best[m.featureCode] = m;
  }
  return best.values.toList();
}

MatchStatus _status(FeatureMatch m) => MatchStatus.parse(m.status.name);

/// По одной плашке на признак и единицу: два фасада с одним признаком не схлопываются.
List<FeatureMatch> pillMatches(Iterable<FeatureMatch> all) {
  final best = <String, FeatureMatch>{};
  for (final m in all) {
    final key = '${m.featureCode}/${m.unitId}';
    final old = best[key];
    if (old == null || _rank[_status(m)]! < _rank[_status(old)]!) best[key] = m;
  }
  return best.values.toList();
}

/// Маршрут отеля; `obs` — наблюдения, чьи доказательства нужно показать и подсветить.
String hotelLink(String hotelId, Iterable<String> observationIds) {
  final ids = observationIds.join(',');
  return ids.isEmpty ? '/hotel/$hotelId' : '/hotel/$hotelId?obs=$ids';
}

/// «2/3»: совпало условий / всего условий.
String scoreText(List<FeatureMatch> distinct, {int unmappedCount = 0}) =>
    '${distinct.where((m) => _status(m) == MatchStatus.match).length}/${distinct.length + unmappedCount}';

String _pillText(FeatureMatch m, {required bool withUnit}) {
  final v = m.value?.value;
  final stale = plain(m.details)['knowledge_status'] == 'stale';
  final text = v is num
      ? formatQuantity(v, m.unit, code: m.featureCode)
      : (_short[m.featureCode] ?? m.title);
  final label = m.unitLabel;
  final progress = researchLabels[plain(m.details)['research_status']];
  final shown = progress != null
      ? '$text · $progress'
      : stale
      ? '$text · устарело'
      : text;
  return withUnit && label != null && label.isNotEmpty ? '$shown · $label' : shown;
}

String _tooltip(FeatureMatch m) {
  final summary = matchSummary(m);
  final conf = '${confidenceWord(m.confidence)} (${confidencePercent(m.confidence)})';
  return '${m.title}${summary.isEmpty ? '' : ': $summary'} · уверенность $conf';
}

/// Ряд плашек признаков (не больше [max]); нажатие ведёт к доказательствам этого признака.
class CardPills extends StatelessWidget {
  const CardPills({
    required this.hotelId,
    required this.matches,
    super.key,
    this.max = 4,
    this.showUnit = false,
  });

  final String hotelId;
  final List<FeatureMatch> matches;
  final int max;
  final bool showUnit;

  @override
  Widget build(BuildContext context) {
    final shown = matches.take(max).toList();
    bool repeated(FeatureMatch m) =>
        matches.where((o) => o.featureCode == m.featureCode).length > 1;
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: [
        for (final m in shown)
          InkWell(
            borderRadius: Radii.s,
            onTap: () => context.go(hotelLink(hotelId, m.observationIds)),
            child: FeaturePill(
              icon: featureIcon(m.featureCode),
              text: _pillText(m, withUnit: showUnit || repeated(m)),
              status: _status(m),
              tooltip: _tooltip(m),
            ),
          ),
      ],
    );
  }
}

/// Квадрат «совпало условий» в духе рейтинга Островка.
class ScoreBox extends StatelessWidget {
  const ScoreBox({
    required this.matches,
    super.key,
    this.unmappedCount = 0,
    this.matchedCount,
    this.totalConditions,
  });

  final List<FeatureMatch> matches;
  final int unmappedCount;
  final int? matchedCount;
  final int? totalConditions;

  @override
  Widget build(BuildContext context) {
    final distinct = distinctMatches(matches);
    final ok = matchedCount ?? distinct.where((m) => _status(m) == MatchStatus.match).length;
    final total = totalConditions ?? distinct.length + unmappedCount;
    final bg = ok == 0 ? Palette.page : Palette.green;
    return Tooltip(
      message: 'Совпадает $ok из $total условий',
      child: Semantics(
        label: 'Совпадает $ok из $total условий',
        excludeSemantics: true,
        // Число без подписи непонятно («2/2» — что это?): под ним слово, как у оценок на агрегаторах.
        child: Container(
          width: 56,
          height: 44,
          alignment: Alignment.center,
          decoration: BoxDecoration(color: bg, borderRadius: Radii.s),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                '$ok/$total',
                style: numeric(
                  size: 14,
                  weight: FontWeight.w700,
                  color: ok == 0 ? Palette.ink2 : Palette.ink,
                ),
              ),
              Text('совпало', style: sans(size: 10, color: ok == 0 ? Palette.ink2 : Palette.ink)),
            ],
          ),
        ),
      ),
    );
  }
}
