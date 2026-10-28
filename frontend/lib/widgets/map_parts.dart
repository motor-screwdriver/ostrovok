import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:odin_app/app/theme.dart';

/// Подложка — только регион (PMTiles Барселоны, bounds из tilejson): дальше отдалять нечего, а на мелких
/// зумах мир повторяется копиями и метки отелей двоятся. Зум ≥ 12 (весь город) и центр внутри региона.
const regionMinZoom = 12.0;
final regionCamera = CameraConstraint.containCenter(
  bounds: LatLngBounds(const LatLng(41.30, 2.03), const LatLng(41.49, 2.25)),
);

/// Метка отеля: белая «таблетка» с номером; выбранная — синяя и крупнее.
class MapPin extends StatelessWidget {
  const MapPin({
    required this.number,
    required this.name,
    required this.focused,
    super.key,
    this.onTap,
  });

  final int number;
  final String name;
  final bool focused;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      label: '$number. $name',
      excludeSemantics: true,
      child: GestureDetector(
        onTap: onTap,
        child: Center(
          child: Container(
            constraints: BoxConstraints(minWidth: focused ? 36 : 30),
            height: focused ? 32 : 26,
            alignment: Alignment.center,
            decoration: BoxDecoration(
              color: focused ? Palette.blue : Palette.surface,
              borderRadius: Radii.s,
              border: Border.all(color: focused ? Palette.blue : Palette.line),
              boxShadow: const [
                BoxShadow(color: Color(0x1F000000), blurRadius: 6, offset: Offset(0, 1)),
              ],
            ),
            child: Text(
              '$number',
              style: numeric(
                size: focused ? 15 : 13,
                weight: FontWeight.w700,
                color: focused ? Colors.white : Palette.blue,
              ),
            ),
          ),
        ),
      ),
    );
  }
}

const _fullAttribution =
    '© участники OpenStreetMap · Protomaps · данные: Catastro, ICGC, Ajuntament de Barcelona';

/// Обязательная атрибуция: короткая строка всегда видна, полная — в подсказке и по нажатию.
class MapAttribution extends StatelessWidget {
  const MapAttribution({super.key});

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: Alignment.bottomLeft,
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: const BoxDecoration(color: Palette.surface, borderRadius: Radii.s),
              child: Text(
                '© OpenStreetMap · Protomaps',
                style: sans(size: 11, color: Palette.ink2),
              ),
            ),
            IconButton(
              tooltip: _fullAttribution,
              onPressed: () => showDialog<void>(
                context: context,
                builder: (_) => AlertDialog(
                  content: const Text(_fullAttribution),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Закрыть'),
                    ),
                  ],
                ),
              ),
              icon: const Icon(Icons.info_outline_rounded, size: 18),
            ),
          ],
        ),
      ),
    );
  }
}

/// Подпись на карте: маленькая плашка с цветной рамкой; тап может раскрыть доказательство.
class MapChip extends StatelessWidget {
  const MapChip({required this.label, required this.color, this.icon, this.onTap, super.key});

  final String label;
  final Color color;
  final IconData? icon;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) => Center(
    child: GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
        decoration: BoxDecoration(
          color: Palette.surface,
          borderRadius: Radii.s,
          border: Border.all(color: color),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (icon != null)
              Icon(icon, size: 14, color: color)
            else
              Text(label, style: Theme.of(context).textTheme.bodySmall),
          ],
        ),
      ),
    ),
  );
}
