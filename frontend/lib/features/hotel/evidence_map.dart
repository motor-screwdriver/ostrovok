/// Панель «Откуда данные»: карта доказательств и легенда-переключатель слоёв.
/// Тап по слою или плашке раскрывает доказательство (инструмент, источник, уверенность).
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/features/hotel/evidence_map_layers.dart';
import 'package:odin_app/features/hotel/evidence_map_proofs.dart';
import 'package:odin_app/features/hotel/evidence_scheme.dart';
import 'package:odin_app/features/hotel/evidence_sheet.dart';
import 'package:odin_app/widgets/hotel_map.dart';
import 'package:odin_app/widgets/panel.dart';

class EvidenceMap extends ConsumerStatefulWidget {
  const EvidenceMap({required this.geometry, super.key});

  final EvidenceGeometry geometry;

  @override
  ConsumerState<EvidenceMap> createState() => _EvidenceMapState();
}

class _EvidenceMapState extends ConsumerState<EvidenceMap> {
  final _hidden = <LayerKind>{};

  @override
  Widget build(BuildContext context) {
    final g = widget.geometry;
    final items = _legendItems(g);
    return Panel(
      title: 'Откуда данные',
      icon: Icons.map_outlined,
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _mapLayer(items),
          const _Hint(),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            children: [
              for (final item in items)
                _LegendChip(
                  item: item,
                  dimmed: _hidden.contains(item.kind),
                  onTap: () => setState(
                    () => _hidden.contains(item.kind)
                        ? _hidden.remove(item.kind)
                        : _hidden.add(item.kind),
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _mapLayer(List<_LegendItem> items) => Semantics(
    label: 'Карта доказательств: ${items.map((i) => i.label).join(', ')}',
    child: SizedBox(
      height: 300,
      child: ref.watch(mapBackendProvider) == MapBackend.none
          ? EvidenceScheme(geometry: widget.geometry, hidden: _hidden)
          : EvidenceLayers(geometry: widget.geometry, hidden: _hidden, onSheet: _showSheet),
    ),
  );

  void _showSheet(String title, EvidenceRef? ref) =>
      showEvidenceSheet(context, title: title, ref: ref);

  List<_LegendItem> _legendItems(EvidenceGeometry g) => [
    if (g.sectors.isNotEmpty)
      _LegendItem(LayerKind.sectors, 'секторы обзора', '${g.sectors.length}', sectorColor(0)),
    if (g.rays.isNotEmpty)
      _LegendItem(LayerKind.rays, 'солнце по месяцам', '${g.rays.length}', Colors.orange),
    if (g.facades.isNotEmpty)
      _LegendItem(LayerKind.facades, 'шум фасадов, дБ', '${g.facades.length}', Palette.green),
    if (g.route.isNotEmpty)
      _LegendItem(
        LayerKind.route,
        g.routeTitle ?? 'маршрут',
        '${g.route.length} точек',
        Palette.green,
      ),
    if (g.blockers.isNotEmpty)
      _LegendItem(LayerKind.blockers, 'что закрывает вид', '${g.blockers.length}', blockerColor),
    if (g.isochrone.isNotEmpty)
      _LegendItem(
        LayerKind.isochrone,
        g.isochroneTitle ?? 'зона пешком',
        '${g.isochrone.length} обл.',
        Palette.green,
      ),
  ];
}

/// Строка-подсказка под картой: как читать слои и откуда они смотрят.
class _Hint extends StatelessWidget {
  const _Hint();

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 8),
    child: Text(
      'Всё — направления от отеля: клинья — что видно из окон, оранжевые лучи — где садится '
      'или встаёт солнце, стрелки — куда смотрят фасады и их шум ночью, красные здания — что закрывает вид, зелёная область — куда можно дойти пешком.',
      style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink2),
    ),
  );
}

class _LegendItem {
  const _LegendItem(this.kind, this.label, this.count, this.color);

  final LayerKind kind;
  final String label;
  final String count;
  final Color color;
}

class _LegendChip extends StatelessWidget {
  const _LegendChip({required this.item, required this.dimmed, required this.onTap});

  final _LegendItem item;
  final bool dimmed;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = dimmed ? Palette.ink3 : Palette.ink;
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        decoration: BoxDecoration(
          color: dimmed ? Colors.transparent : Palette.blueTint,
          borderRadius: Radii.s,
          border: Border.all(color: Palette.line),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 8,
              height: 8,
              decoration: BoxDecoration(
                color: dimmed ? Palette.line : item.color,
                shape: BoxShape.circle,
              ),
            ),
            const SizedBox(width: 6),
            Text(
              dimmed ? '${item.label} — скрыто' : '${item.label} · ${item.count}',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(color: color),
            ),
          ],
        ),
      ),
    );
  }
}
