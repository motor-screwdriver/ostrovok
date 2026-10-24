import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/value_text.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/status_mark.dart';

const _codes = [
  'sea_view',
  'sunset_view',
  'quiet_side',
  'walk_to_beach',
  'walk_to_metro',
  'pets_allowed',
  'air_quality',
  'stars_official',
];

/// «Главное»: до шести ключевых фактов плашками, сразу под шапкой.
class SummaryStrip extends StatelessWidget {
  const SummaryStrip({required this.features, super.key});

  final List<FeatureValueView> features;

  @override
  Widget build(BuildContext context) {
    final pills = summaryPills(features);
    if (pills.isEmpty) return const SizedBox.shrink();
    return Panel(
      title: 'Главное',
      icon: Icons.checklist_rounded,
      child: Wrap(spacing: 8, runSpacing: 8, children: pills),
    );
  }
}

List<Widget> summaryPills(List<FeatureValueView> features) {
  final known = <Widget>[];
  final unknown = <Widget>[];
  for (final code in _codes) {
    final views = features
        .where(
          (f) => f.featureCode == code || (code == 'stars_official' && f.featureCode == 'stars'),
        )
        .toList();
    if (views.isEmpty) continue;
    final v = _best(views);
    if (v == null) continue;
    final status = isConflict(v)
        ? MatchStatus.conflict
        : isUnknown(v)
        ? MatchStatus.unknown
        : MatchStatus.match;
    final pill = FeaturePill(
      icon: featureIcon(code, group: v.group),
      text: isUnknown(v) ? v.title : _text(code, v),
      status: status,
      tooltip: '${v.title}: ${valueText(v)}',
    );
    (status == MatchStatus.unknown ? unknown : known).add(pill);
  }
  return known.isEmpty ? unknown.take(3).toList() : known.take(6).toList();
}

/// Лучшая сторона: конфликт важнее, «да» лучше «нет», числа — наименьшее; «нет» не показываем.
FeatureValueView? _best(List<FeatureValueView> views) {
  final conflict = views.where(isConflict);
  if (conflict.isNotEmpty) return conflict.first;
  final known = views.where((v) => !isUnknown(v)).toList();
  if (known.isEmpty) return views.first;
  final good = known.where((v) => v.value!.value != false).toList();
  if (good.isEmpty) return null;
  num floor(FeatureValueView v) =>
      plain(v.details)['from_floor'] is num ? plain(v.details)['from_floor']! as num : 99;
  num key(FeatureValueView v) => switch (v.value!.value) {
    final num n => n,
    _ => floor(v),
  };
  return (good..sort((a, b) => key(a).compareTo(key(b)))).first;
}

String _text(String code, FeatureValueView v) {
  final d = plain(v.details);
  final from = d['from_floor'];
  final floor = from is num && from > 0 ? ' с ${from.round()} эт.' : '';
  final db = d['db'] is num ? ' · ${'${formatNumber(d['db']! as num)} дБ'}' : '';
  return switch (code) {
    'sea_view' => 'море$floor',
    'sunset_view' => 'закат$floor',
    'quiet_side' => 'тихо$db',
    'walk_to_beach' => '${shortValue(v)} до пляжа',
    'walk_to_metro' => '${shortValue(v)} до метро',
    'pets_allowed' => 'с питомцами',
    'air_quality' => 'воздух ${shortValue(v)}',
    _ => shortValue(v),
  };
}
