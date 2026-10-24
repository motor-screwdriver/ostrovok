import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/facade.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotel/compass_model.dart';
import 'package:odin_app/features/hotel/compass_painter.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';
import 'package:odin_app/widgets/panel.dart';

/// Компас фасадов: круг на 8 секторов, слой «Море / Закат / Тишина», детали выбранной стороны.
class FacadeCompass extends StatefulWidget {
  const FacadeCompass({required this.units, required this.features, super.key});

  final List<Unit> units;
  final List<FeatureValueView> features;

  @override
  State<FacadeCompass> createState() => _FacadeCompassState();
}

class _FacadeCompassState extends State<FacadeCompass> {
  CompassLayer? _layer;
  String? _picked;

  @override
  Widget build(BuildContext context) {
    final sides = buildSides(widget.units, widget.features);
    if (sides.isEmpty) return const SizedBox.shrink();
    final init = initialCompass(sides, EvidenceHighlight.of(context));
    final layer = _layer ?? init.layer;
    final selected = _picked ?? (_layer == null ? init.side : bestSide(layer, sides));
    return RepaintBoundary(
      child: Panel(
        title: 'Стороны здания',
        icon: Icons.explore_rounded,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SegmentedButton<CompassLayer>(
              showSelectedIcon: false,
              segments: [
                for (final l in CompassLayer.values)
                  ButtonSegment(value: l, icon: Icon(l.icon, size: 18), label: Text(l.label)),
              ],
              selected: {layer},
              onSelectionChanged: (s) => setState(() {
                _layer = s.first;
                _picked = null;
              }),
            ),
            const SizedBox(height: 16),
            _dial(sides, selected, layer),
            if (selected != null && sides[selected] != null) ...[
              const Divider(height: 24),
              _SideDetail(data: sides[selected]!, layer: layer),
            ],
          ],
        ),
      ),
    );
  }

  Widget _dial(Map<String, SideData> sides, String? selected, CompassLayer layer) => Center(
    child: LayoutBuilder(
      builder: (context, c) {
        final side = c.maxWidth.clamp(0, 280).toDouble();
        final size = Size.square(side);
        return GestureDetector(
          onTapUp: (d) {
            final hit = CompassPainter.sideAt(size, d.localPosition);
            if (hit != null && sides.containsKey(hit)) setState(() => _picked = hit);
          },
          child: Semantics(
            container: true,
            explicitChildNodes: true,
            label: 'Компас фасадов, север сверху',
            child: CustomPaint(
              key: const ValueKey('compass-dial'),
              size: size,
              painter: CompassPainter(layer: layer, sides: sides, selected: selected),
            ),
          ),
        );
      },
    ),
  );
}

class _SideDetail extends StatelessWidget {
  const _SideDetail({required this.data, required this.layer});

  final SideData data;
  final CompassLayer layer;

  @override
  Widget build(BuildContext context) {
    final floors = floorRange(data.unit);
    final name = sideLabel(data.side);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Text(
              '${name[0].toUpperCase()}${name.substring(1)}',
              style: Theme.of(context).textTheme.titleSmall,
            ),
            if (floors != null) ...[
              const SizedBox(width: 8),
              Text(floors, style: Theme.of(context).textTheme.bodySmall),
            ],
          ],
        ),
        const SizedBox(height: 8),
        for (final l in CompassLayer.values) _row(context, l),
      ],
    );
  }

  Widget _row(BuildContext context, CompassLayer l) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 4),
    child: Row(
      children: [
        Icon(l.icon, size: 20, color: l == layer ? Palette.blue : Palette.ink3),
        const SizedBox(width: 8),
        SizedBox(width: 64, child: Text(l.label, style: Theme.of(context).textTheme.bodySmall)),
        Expanded(
          child: Text(
            layerValue(l, data.of(l)),
            style: numeric(weight: l == layer ? FontWeight.w700 : FontWeight.w500),
          ),
        ),
      ],
    ),
  );
}
