import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/hotel/feature_block.dart';

/// Признаки без данных одной строкой: иконки с подсказками, раскрытие — обычные строки признаков.
class UnknownSummary extends StatefulWidget {
  const UnknownSummary({required this.groups, super.key, this.blocks});

  /// Значения по признакам, у которых данных нет.
  final List<List<FeatureValueView>> groups;

  /// Строки для раскрытия; по умолчанию обычные [FeatureBlock].
  final List<Widget>? blocks;

  @override
  State<UnknownSummary> createState() => _UnknownSummaryState();
}

class _UnknownSummaryState extends State<UnknownSummary> {
  var _open = false;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      _header(),
      if (_open)
        for (final b in widget.blocks ?? _defaultBlocks()) ...[const Divider(height: 1), b],
    ],
  );

  Widget _header() {
    final names = widget.groups.map((g) => featureTitle(g.first.title)).join(', ');
    return Semantics(
      button: true,
      expanded: _open,
      label: 'Нет данных: $names',
      excludeSemantics: true,
      child: InkWell(
        onTap: () => setState(() => _open = !_open),
        borderRadius: Radii.s,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 52),
          child: Row(
            children: [
              const Icon(Icons.help_outline_rounded, color: Palette.ink3),
              const SizedBox(width: 12),
              Text(
                'Нет данных',
                style: sans(color: Palette.ink2, weight: FontWeight.w500),
              ),
              const SizedBox(width: 12),
              Expanded(child: _icons()),
              Icon(
                _open ? Icons.expand_less_rounded : Icons.expand_more_rounded,
                color: Palette.ink2,
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _icons() => Wrap(
    spacing: 6,
    runSpacing: 4,
    children: [
      for (final g in widget.groups)
        Tooltip(
          message: featureTitle(g.first.title),
          child: Icon(
            featureIcon(g.first.featureCode, group: g.first.group),
            size: 20,
            color: Palette.ink3,
          ),
        ),
    ],
  );

  List<Widget> _defaultBlocks() => [
    for (final g in widget.groups) FeatureBlock(title: featureTitle(g.first.title), views: g),
  ];
}
