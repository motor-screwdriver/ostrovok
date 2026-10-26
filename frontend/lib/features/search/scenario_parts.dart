/// Разбор сценария в карточке выдачи: чем собран составной признак у этого отеля.
library;

import 'package:built_collection/built_collection.dart';
import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Часть сценария -> статус плашки: значение False — это осознанное «нет», а не «нет данных».
MatchStatus partStatus(ScenarioPart p) {
  if (p.status == ScenarioPartStatusEnum.conflict) return MatchStatus.conflict;
  if (p.status == ScenarioPartStatusEnum.unknown) return MatchStatus.unknown;
  final v = p.value?.value;
  if (v == null) return MatchStatus.unknown;
  if (v == false) return MatchStatus.mismatch;
  return MatchStatus.match;
}

/// Все разборы сценариев карточки: по строке на каждый составной признак из запроса.
class ScenarioRows extends StatelessWidget {
  const ScenarioRows({required this.matches, super.key});

  final List<FeatureMatch> matches;

  @override
  Widget build(BuildContext context) {
    final composite = matches.where((m) => m.parts?.isNotEmpty ?? false).toList();
    if (composite.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final m in composite) ...[const SizedBox(height: 8), ScenarioPartsRow(match: m)],
      ],
    );
  }
}

/// «Спокойно с детьми · 2 из 3» и по плашке на каждую часть сценария.
class ScenarioPartsRow extends StatelessWidget {
  const ScenarioPartsRow({required this.match, super.key});

  final FeatureMatch match;

  @override
  Widget build(BuildContext context) {
    final parts = match.parts ?? BuiltList<ScenarioPart>();
    if (parts.isEmpty) return const SizedBox.shrink();
    final ok = parts.where((p) => partStatus(p) == MatchStatus.match).length;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '${match.title} · $ok из ${parts.length}',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(fontWeight: FontWeight.w600),
        ),
        const SizedBox(height: 4),
        Wrap(
          spacing: 6,
          runSpacing: 6,
          children: [
            for (final p in parts)
              FeaturePill(
                icon: featureIcon(p.featureCode),
                text: p.title,
                status: partStatus(p),
                tooltip: _tooltip(p),
              ),
          ],
        ),
      ],
    );
  }
}

String _tooltip(ScenarioPart p) {
  final where = p.unitLabel == null || p.unitLabel!.isEmpty ? '' : ' · ${p.unitLabel}';
  return '${p.title}$where · уверенность ${confidenceWord(p.confidence)} (${confidencePercent(p.confidence)})';
}
