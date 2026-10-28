import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/compare/compare_cell.dart';
import 'package:odin_app/widgets/hotel_photo.dart';

const _minCol = 180.0;

/// Таблица: шапка с отелями закреплена, строки сгруппированы, различающиеся подсвечены.
class CompareTable extends ConsumerWidget {
  const CompareTable({required this.hotels, required this.rows, super.key});

  final List<HotelSummary> hotels;
  final List<CompareRow> rows;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final groups = {
      for (final f in ref.watch(catalogProvider).asData?.value ?? <FeatureInfo>[])
        f.spec.code: snake(f.spec.group.name),
    };
    return LayoutBuilder(
      builder: (context, c) {
        final label = c.maxWidth < 600 ? 150.0 : 220.0;
        final col = ((c.maxWidth - 32 - label) / hotels.length).clamp(_minCol, 600.0);
        final width = label + col * hotels.length;
        return Padding(
          padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
          child: Align(
            alignment: Alignment.topCenter,
            child: ClipRRect(
              borderRadius: Radii.m,
              child: ColoredBox(
                color: Palette.surface,
                child: SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: SizedBox(width: width, child: _grid(groups, label, col, width)),
                ),
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _grid(Map<String, String> groups, double label, double col, double width) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      _Head(hotels: hotels, label: label, col: col),
      const Divider(),
      Flexible(
        child: ListView(
          shrinkWrap: true,
          children: _body(groups, hotels, label: label, col: col, width: width),
        ),
      ),
    ],
  );

  List<Widget> _body(
    Map<String, String> groups,
    List<HotelSummary> hotels, {
    required double label,
    required double col,
    required double width,
  }) {
    final by = <String?, List<CompareRow>>{};
    for (final r in rows) {
      by.putIfAbsent(groups[r.featureCode], () => []).add(r);
    }
    final keys = [
      ...groupOrder.where(by.containsKey),
      ...by.keys.where((k) => k != null && !groupOrder.contains(k)),
      if (by.containsKey(null)) null,
    ];
    return [
      for (final k in keys) ...[
        if (k != null) _GroupRow(group: k, width: width),
        for (final r in by[k]!) _Row(row: r, hotels: hotels, label: label, col: col),
      ],
    ];
  }
}

class _Head extends StatelessWidget {
  const _Head({required this.hotels, required this.label, required this.col});

  final List<HotelSummary> hotels;
  final double label;
  final double col;

  @override
  Widget build(BuildContext context) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      SizedBox(width: label),
      for (final h in hotels)
        SizedBox(
          width: col,
          child: InkWell(
            onTap: () => context.go('/hotel/${h.id}'),
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  HotelPhoto(url: h.photoUrl, hotelId: h.id, width: 120, height: 80),
                  const SizedBox(height: 8),
                  Semantics(
                    link: true,
                    child: Text(
                      h.name,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.titleSmall,
                    ),
                  ),
                  if (h.district != null)
                    Text(h.district!, style: Theme.of(context).textTheme.bodySmall),
                ],
              ),
            ),
          ),
        ),
    ],
  );
}

class _GroupRow extends StatelessWidget {
  const _GroupRow({required this.group, required this.width});

  final String group;
  final double width;

  @override
  Widget build(BuildContext context) => Container(
    width: width,
    color: Palette.page,
    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
    child: Row(
      children: [
        Icon(groupIcon(group), size: 18, color: Palette.blue),
        const SizedBox(width: 8),
        Text(groupLabel(group), style: Theme.of(context).textTheme.titleSmall),
      ],
    ),
  );
}

class _Row extends StatelessWidget {
  const _Row({required this.row, required this.hotels, required this.label, required this.col});

  final CompareRow row;
  final List<HotelSummary> hotels;
  final double label;
  final double col;

  @override
  Widget build(BuildContext context) {
    final byHotel = {for (final c in row.cells) c.hotelId: c};
    return DecoratedBox(
      key: ValueKey(differsOnScreen(row) ? 'diff-${row.featureCode}' : 'same-${row.featureCode}'),
      decoration: BoxDecoration(
        color: differsOnScreen(row) ? Palette.blueTint : null,
        border: const Border(bottom: BorderSide(color: Palette.line)),
      ),
      child: Row(
        children: [
          SizedBox(
            width: label,
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  Icon(featureIcon(row.featureCode), size: 20, color: Palette.ink2),
                  const SizedBox(width: 10),
                  Expanded(child: Text(row.title, style: Theme.of(context).textTheme.labelLarge)),
                ],
              ),
            ),
          ),
          for (final h in hotels)
            SizedBox(
              width: col,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: CompareCell(cell: byHotel[h.id], unit: row.valueUnit, code: row.featureCode),
              ),
            ),
        ],
      ),
    );
  }
}
