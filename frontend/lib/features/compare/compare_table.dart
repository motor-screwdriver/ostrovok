import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/compare/compare_cell.dart';
import 'package:odin_app/features/compare/compare_head.dart';

/// С этой ширины подпись строки — колонкой слева; уже — строкой над значениями (как в мобильных сравнениях).
const _sideLabels = 720.0;

/// Таблица сравнения: шапка с отелями закреплена (листаются только строки), строки по группам,
/// лучший ответ в строке подсвечен, итог «лучше в N» — в шапке колонки.
class CompareTable extends ConsumerWidget {
  const CompareTable({required this.hotels, required this.rows, required this.onRemove, super.key});

  final List<HotelSummary> hotels;
  final List<CompareRow> rows;

  /// null — убирать нельзя (осталось два отеля: сравнивать будет не с чем).
  final ValueChanged<String>? onRemove;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final specs = {
      for (final f in ref.watch(catalogProvider).asData?.value ?? <FeatureInfo>[])
        f.spec.code: f.spec,
    };
    final best = {
      for (final r in rows)
        r.featureCode: bestInRow(r, attention: specs[r.featureCode]?.attention ?? false),
    };
    return LayoutBuilder(
      builder: (context, c) {
        final side = c.maxWidth >= _sideLabels;
        final layout = _Layout(
          label: side ? 232 : 0,
          col: (c.maxWidth - (side ? 232 : 0)) / hotels.length,
        );
        return Column(
          children: [
            _head(best, layout, compact: !side),
            const Divider(height: 1),
            Expanded(child: _rows(specs, best, layout)),
          ],
        );
      },
    );
  }

  Widget _head(Map<String, Set<String>> best, _Layout layout, {required bool compact}) => Padding(
    padding: const EdgeInsets.only(bottom: 16),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (layout.label > 0) SizedBox(width: layout.label, child: const _Legend()),
        for (final h in hotels)
          SizedBox(
            width: layout.col,
            child: Padding(
              padding: EdgeInsets.symmetric(horizontal: compact ? 4 : 10),
              child: CompareHotelHead(
                hotel: h,
                wins: best.values.where((s) => s.contains(h.id)).length,
                onRemove: onRemove == null ? null : () => onRemove!(h.id),
                compact: compact,
              ),
            ),
          ),
      ],
    ),
  );

  Widget _rows(Map<String, FeatureSpec> specs, Map<String, Set<String>> best, _Layout layout) =>
      ListView(
        padding: const EdgeInsets.only(bottom: 24),
        children: [
          for (final (group, list) in _grouped(specs)) ...[
            if (group != null) _GroupTitle(group),
            for (final r in list)
              _Row(
                row: r,
                hotels: hotels,
                layout: layout,
                best: best[r.featureCode]!,
                attention: specs[r.featureCode]?.attention ?? false,
              ),
          ],
        ],
      );

  /// Строки по группам каталога в его порядке; признак без группы — в конце.
  List<(String?, List<CompareRow>)> _grouped(Map<String, FeatureSpec> specs) {
    final by = <String?, List<CompareRow>>{};
    for (final r in rows) {
      final group = specs[r.featureCode]?.group.name;
      by.putIfAbsent(group == null ? null : snake(group), () => []).add(r);
    }
    final keys = [
      ...groupOrder.where(by.containsKey),
      ...by.keys.where((k) => k != null && !groupOrder.contains(k)),
      if (by.containsKey(null)) null,
    ];
    return [for (final k in keys) (k, by[k]!)];
  }
}

class _Layout {
  const _Layout({required this.label, required this.col});

  final double label;
  final double col;
}

class _Legend extends StatelessWidget {
  const _Legend();

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 4, right: 16),
    child: Row(
      children: [
        Container(
          width: 14,
          height: 14,
          decoration: const BoxDecoration(color: Palette.greenTint, borderRadius: Radii.s),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text('лучший ответ в строке', style: sans(size: 12, color: Palette.ink2)),
        ),
      ],
    ),
  );
}

class _GroupTitle extends StatelessWidget {
  const _GroupTitle(this.group);

  final String group;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(4, 24, 4, 8),
    child: Row(
      children: [
        Icon(groupIcon(group), size: 18, color: Palette.blue),
        const SizedBox(width: 8),
        Text(groupLabel(group), style: sans(size: 15, weight: FontWeight.w700)),
      ],
    ),
  );
}

class _Row extends StatelessWidget {
  const _Row({
    required this.row,
    required this.hotels,
    required this.layout,
    required this.best,
    required this.attention,
  });

  final CompareRow row;
  final List<HotelSummary> hotels;
  final _Layout layout;
  final Set<String> best;
  final bool attention;

  @override
  Widget build(BuildContext context) {
    final byHotel = {for (final c in row.cells) c.hotelId: c};
    final cells = [
      for (final h in hotels)
        SizedBox(
          width: layout.col,
          child: _Value(
            highlighted: best.contains(h.id),
            child: CompareCell(
              cell: byHotel[h.id],
              unit: row.valueUnit,
              code: row.featureCode,
              attention: attention,
            ),
          ),
        ),
    ];
    return DecoratedBox(
      key: ValueKey(differsOnScreen(row) ? 'diff-${row.featureCode}' : 'same-${row.featureCode}'),
      decoration: const BoxDecoration(
        border: Border(top: BorderSide(color: Palette.line)),
      ),
      child: layout.label > 0
          ? Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(width: layout.label, child: _label()),
                ...cells,
              ],
            )
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _label(),
                Row(crossAxisAlignment: CrossAxisAlignment.start, children: cells),
              ],
            ),
    );
  }

  Widget _label() => Padding(
    padding: EdgeInsets.fromLTRB(4, 14, 12, layout.label > 0 ? 14 : 2),
    child: Row(
      children: [
        Icon(featureIcon(row.featureCode), size: 18, color: Palette.ink3),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            row.title,
            style: sans(size: 14, weight: FontWeight.w500, color: Palette.ink),
          ),
        ),
      ],
    ),
  );
}

/// Ячейка со своей подложкой: лучший ответ — зелёной, остальные — без.
class _Value extends StatelessWidget {
  const _Value({required this.highlighted, required this.child});

  final bool highlighted;
  final Widget child;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.all(4),
    child: DecoratedBox(
      decoration: BoxDecoration(
        color: highlighted ? Palette.greenTint : null,
        borderRadius: Radii.s,
      ),
      child: Padding(padding: const EdgeInsets.all(8), child: child),
    ),
  );
}
