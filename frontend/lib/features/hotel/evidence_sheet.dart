/// Нижний лист «откуда слой карты»: инструмент, источник, уверенность, дата, параметры расчёта.
library;

import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/widgets/confidence_bar.dart';

String rayTitle(SunRay ray) => switch (ray.ref?.params['event']) {
  'sunset' => 'Закат из окна',
  'sunrise' => 'Рассвет над морем',
  _ => 'Солнце из окна',
};

/// Короткое слово для плашки: «закат · Июл» вместо одинокого месяца.
String rayShort(SunRay ray) => switch (ray.ref?.params['event']) {
  'sunset' => 'закат',
  'sunrise' => 'рассвет',
  _ => 'солнце',
};

/// Диапазон месяцев группы лучей: один — «май», несколько — «май–авг», все 12 — «круглый год».
String rayMonthSpan(List<SunRay> rays) {
  final m = rays.map((r) => r.month).toSet().toList()..sort();
  if (m.length == 12) return 'круглый год';
  return m.length == 1 ? monthShort(m.first) : '${monthShort(m.first)}–${monthShort(m.last)}';
}

/// Открывает лист доказательства слоя: [title] — название слоя («Вид на море»).
Future<void> showEvidenceSheet(BuildContext context, {required String title, EvidenceRef? ref}) {
  return showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (_) => EvidenceSheet(title: title, ref: ref),
  );
}

class EvidenceSheet extends StatelessWidget {
  const EvidenceSheet({required this.title, required this.ref, super.key});

  final String title;
  final EvidenceRef? ref;

  @override
  Widget build(BuildContext context) => switch (ref) {
    null => _NoEvidence(title: title),
    final r => _Sheet(title: title, ref: r),
  };
}

/// Слою не хватило доказательства (наблюдение без evidence) — честно говорим об этом.
class _NoEvidence extends StatelessWidget {
  const _NoEvidence({required this.title});

  final String title;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
    child: Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(title, style: Theme.of(context).textTheme.titleMedium),
        const SizedBox(height: 8),
        Text(
          'У наблюдения нет сохранённых параметров расчёта.',
          style: Theme.of(context).textTheme.bodySmall,
        ),
      ],
    ),
  );
}

class _Sheet extends StatelessWidget {
  const _Sheet({required this.title, required this.ref});

  final String title;
  final EvidenceRef ref;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(title, style: t.textTheme.titleMedium),
          const SizedBox(height: 2),
          Text(
            '${sourceLabel(ref.source)} · проверено ${formatDateShort(ref.observedAt)}',
            style: t.textTheme.bodySmall?.copyWith(color: Palette.ink2),
          ),
          const SizedBox(height: 12),
          _Row(
            icon: Icons.verified_outlined,
            label: 'Уверенность',
            child: Row(
              children: [
                ConfidenceBar(ref.confidence),
                const SizedBox(width: 8),
                Text(confidencePercent(ref.confidence.toDouble()), style: numeric(size: 12)),
              ],
            ),
          ),
          if (ref.tool case final tool?)
            _Row(
              icon: Icons.construction_rounded,
              label: 'Инструмент',
              child: Text(tool, style: numeric(size: 12)),
            ),
          if (ref.params.isNotEmpty) ..._params(t.textTheme),
        ],
      ),
    );
  }

  List<Widget> _params(TextTheme t) => [
    const SizedBox(height: 12),
    Text('Параметры расчёта', style: t.labelSmall?.copyWith(color: Palette.ink2)),
    const SizedBox(height: 6),
    for (final e in ref.params.entries.where((e) => e.value != null))
      Padding(
        padding: const EdgeInsets.only(bottom: 2),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(
              width: 150,
              child: Text(_paramLabel(e.key), style: t.bodySmall?.copyWith(color: Palette.ink2)),
            ),
            Expanded(child: Text(_paramValue(e.value), style: t.bodySmall)),
          ],
        ),
      ),
  ];
}

class _Row extends StatelessWidget {
  const _Row({required this.icon, required this.label, required this.child});

  final IconData icon;
  final String label;
  final Widget child;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 10),
    child: Row(
      children: [
        Icon(icon, size: 16, color: Palette.ink2),
        const SizedBox(width: 8),
        SizedBox(
          width: 120,
          child: Text(
            label,
            style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink2),
          ),
        ),
        Expanded(child: child),
      ],
    ),
  );
}

const _paramLabels = {
  'tool': 'инструмент',
  'target': 'цель',
  'event': 'событие',
  'profile': 'профиль',
  'sector_deg': 'ширина сектора, °',
  'facade_azimuth': 'азимут фасада, °',
  'max_ray_m': 'дальность луча, м',
  'max_distance_m': 'макс. дистанция, м',
  'min_share': 'порог видимости',
  'open_horizon_deg': 'открытый горизонт, °',
  'reference': 'опорные даты',
  'facades_checked': 'фасадов проверено',
  'candidates_routed': 'маршрутов построено',
  'stale_cache': 'кэш устарел',
};

String _paramLabel(String key) => _paramLabels[key] ?? key;

String _paramValue(Object? v) {
  if (v is num) return formatNumber(v);
  if (v is bool) return v ? 'да' : 'нет';
  return v.toString();
}
