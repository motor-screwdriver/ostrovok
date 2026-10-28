import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';

/// Распознано ли хоть одно условие: признак или фильтр по этажу/стороне.
bool queryUnderstood(ParsedQuery p) =>
    p.must.isNotEmpty || p.nice.isNotEmpty || p.unitFilter != null || p.location != null;

/// Only a rejection of the whole query can hide search results.
bool searchRejected(SearchResponse response) => response.pendingFeatures.any(
  (p) => p.status == PendingFeatureStatusEnum.rejected && p.requestId == null,
);

/// «Нашли N отелей» + разобранные условия маленькими неинтерактивными чипами.
class ResultsHeader extends StatelessWidget {
  const ResultsHeader({required this.response, super.key, this.trailing});

  final SearchResponse response;

  /// Справа от заголовка (переключатель «Список/Лента»): чипы условий идут ниже на всю ширину,
  /// а не сжимаются в столбик рядом с переключателем.
  final Widget? trailing;

  static String title(int n) {
    final tail = n % 100;
    final word = tail >= 11 && tail <= 14
        ? 'отелей'
        : switch (n % 10) {
            1 => 'отель',
            2 || 3 || 4 => 'отеля',
            _ => 'отелей',
          };
    return 'Нашли $n $word';
  }

  @override
  Widget build(BuildContext context) {
    final p = response.parsed;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (queryUnderstood(p)) _titleRow(context),
        if (queryUnderstood(p) || p.unmapped.isNotEmpty) ...[
          if (queryUnderstood(p)) const SizedBox(height: 8),
          Wrap(
            spacing: 6,
            runSpacing: 6,
            children: [
              ..._unitChips(p.unitFilter),
              for (final c in p.must) _Cond(icon: featureIcon(c.featureCode), text: _text(c)),
              for (final c in p.nice)
                _Cond(icon: featureIcon(c.featureCode), text: _text(c), nice: true),
              if (p.unmapped.isNotEmpty)
                _Cond(
                  icon: Icons.help_outline_rounded,
                  text: p.unmapped.join(', '),
                  tooltip: 'Условие пока не проверено',
                  grey: true,
                ),
            ],
          ),
        ],
      ],
    );
  }

  Widget _titleRow(BuildContext context) => Row(
    children: [
      Expanded(
        child: Semantics(
          header: true,
          liveRegion: true,
          child: Text(
            title(response.results.length),
            style: Theme.of(context).textTheme.titleMedium,
          ),
        ),
      ),
      ?trailing,
    ],
  );

  /// Фильтр по этажу и стороне света («с 5 этажа», «запад») — чипами с иконками.
  static List<Widget> _unitChips(UnitFilter? f) {
    if (f == null) return const [];
    final from = f.floorFrom;
    final to = f.floorTo;
    final floor = switch ((from, to)) {
      (null, null) => null,
      (final a?, null) => 'с $a этажа',
      (null, final b?) => 'до $b этажа',
      (final a?, final b?) when a == b => '$a этаж',
      (final a?, final b?) => 'этажи $a–$b',
    };
    final sides = (f.sides ?? const <UnitFilterSidesEnum>[]).map((s) => sideLabel(s.name)).toList();
    return [
      if (floor != null) _Cond(icon: Icons.stairs_rounded, text: floor, tooltip: 'этаж номера'),
      if (sides.isNotEmpty)
        _Cond(icon: Icons.explore_rounded, text: sides.join(', '), tooltip: 'сторона света окон'),
    ];
  }

  static String _text(Condition c) => c.sourceText ?? c.featureCode;
}

class _Cond extends StatelessWidget {
  const _Cond({
    required this.icon,
    required this.text,
    this.nice = false,
    this.grey = false,
    this.tooltip,
  });

  final IconData icon;
  final String text;
  final bool nice;
  final bool grey;
  final String? tooltip;

  @override
  Widget build(BuildContext context) {
    final chip = Container(
      constraints: const BoxConstraints(maxWidth: 260),
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: grey
            ? Palette.page
            : nice
            ? null
            : Palette.blueTint,
        border: nice ? Border.all(color: Palette.line) : null,
        borderRadius: Radii.s,
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: grey ? Palette.ink2 : Palette.blue),
          const SizedBox(width: 4),
          Flexible(
            child: Text(
              text,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: sans(size: 13, weight: FontWeight.w500),
            ),
          ),
        ],
      ),
    );
    final msg = tooltip ?? (nice ? 'желательно' : null);
    return msg == null ? chip : Tooltip(message: msg, child: chip);
  }
}

/// Одна строка про недоступные источники; подробности — в подсказке.
class DegradedRow extends StatelessWidget {
  const DegradedRow(this.parts, {super.key});

  final List<String> parts;

  static String _name(String code) => switch (code) {
    'llm' => 'языковая модель: разбор и объяснения упрощены',
    final c when c.startsWith('mcp:') => 'источник «${c.substring(4)}»',
    final c => c,
  };

  @override
  Widget build(BuildContext context) {
    return Tooltip(
      message: parts.map(_name).join('\n'),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: const BoxDecoration(color: Palette.amberTint, borderRadius: Radii.s),
        child: Row(
          children: [
            const Icon(Icons.info_outline_rounded, size: 18, color: Palette.amber),
            const SizedBox(width: 8),
            Text('Часть источников недоступна', style: sans(size: 13, weight: FontWeight.w500)),
          ],
        ),
      ),
    );
  }
}
