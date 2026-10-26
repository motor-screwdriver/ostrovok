/// «Паспорт отеля»: насколько данные карточки полны и свежи — доверие видно до чтения признаков.
library;

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/widgets/panel.dart';

class HotelPassport extends StatefulWidget {
  const HotelPassport({required this.features, required this.catalog, super.key});

  final List<FeatureValueView> features;

  /// Каталог задаёт знаменатель: сколько признаков система вообще умеет знать об отеле.
  final List<FeatureInfo> catalog;

  @override
  State<HotelPassport> createState() => _HotelPassportState();
}

class _HotelPassportState extends State<HotelPassport> {
  var _gaps = false;

  @override
  Widget build(BuildContext context) {
    final knownCodes = {
      for (final f in widget.features)
        if (!isUnknown(f)) f.featureCode,
    };
    final total = widget.catalog.isEmpty ? 1 : widget.catalog.length;
    final freshness = _freshness(
      widget.features.where((f) => f.updatedAt != null).map((f) => f.updatedAt!),
    );
    final needsCheck = widget.features
        .where((f) => isConflict(f) || f.status == FeatureValueStatusEnum.stale)
        .length;
    final missing = [
      for (final f in widget.catalog)
        if (!knownCodes.contains(f.spec.code)) f.spec.titleRu,
    ];
    return Panel(
      title: 'Паспорт отеля',
      icon: Icons.fact_check_outlined,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _bar(knownCodes.length, total),
          const SizedBox(height: 8),
          Text(
            ['признаков известно', if (freshness != null) 'обновлено $freshness'].join(' · '),
            style: Theme.of(context).textTheme.bodySmall,
          ),
          if (needsCheck > 0) _needsCheck(needsCheck),
          // Честный пробел: каких признаков нет — видно до чтения карточки.
          if (missing.isNotEmpty) ..._gapsBlock(missing),
        ],
      ),
    );
  }

  Widget _needsCheck(int n) => Padding(
    padding: const EdgeInsets.only(top: 2),
    child: Text('$n признака требуют проверки', style: sans(size: 12, color: Palette.ink2)),
  );

  List<Widget> _gapsBlock(List<String> missing) {
    final shown = _gaps ? missing : missing.take(4).toList();
    final rest = missing.length - shown.length;
    return [
      const SizedBox(height: 4),
      Align(
        alignment: Alignment.centerLeft,
        child: TextButton(
          style: TextButton.styleFrom(
            minimumSize: const Size(0, 32),
            padding: const EdgeInsets.symmetric(horizontal: 4),
          ),
          onPressed: () => setState(() => _gaps = !_gaps),
          child: Text(
            _gaps ? 'Скрыть пробелы' : 'Нет данных: ${missing.length}',
            style: sans(size: 13, color: Palette.blue),
          ),
        ),
      ),
      if (_gaps)
        Wrap(
          spacing: 6,
          runSpacing: 6,
          children: [
            for (final t in shown)
              Chip(
                label: Text(t, style: sans(size: 12, color: Palette.ink2)),
                visualDensity: VisualDensity.compact,
                backgroundColor: Palette.page,
              ),
            if (rest > 0)
              Chip(
                label: Text('и ещё $rest', style: sans(size: 12, color: Palette.ink2)),
                visualDensity: VisualDensity.compact,
                backgroundColor: Palette.page,
              ),
          ],
        ),
    ];
  }

  /// Самая поздняя дата обновления — паспорт показывает свежесть целиком.
  String? _freshness(Iterable<DateTime> dates) =>
      dates.isEmpty ? null : formatDateShort(dates.reduce((a, b) => a.isAfter(b) ? a : b));

  Widget _bar(int known, int total) => Row(
    children: [
      Expanded(
        child: ClipRRect(
          borderRadius: Radii.s,
          child: LinearProgressIndicator(
            value: known / total,
            minHeight: 8,
            backgroundColor: Palette.line,
          ),
        ),
      ),
      const SizedBox(width: 12),
      Text('$known / $total', style: numeric(size: 18, weight: FontWeight.w700)),
    ],
  );
}
