import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/config.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/map_parts.dart';
import 'package:odin_app/widgets/map_pins.dart';

/// Подложка: растр из PMTiles региона (tileserver-gl за шлюзом) или без карты (тесты).
enum MapBackend { raster, none }

final mapBackendProvider = Provider<MapBackend>((ref) => MapBackend.raster);

const emptyMapCenter = LatLng(41.3874, 2.1686); // Барселона

/// Карта выдачи: пронумерованные маркеры отелей, атрибуция OSM и источников.
class HotelMap extends ConsumerStatefulWidget {
  const HotelMap({required this.hotels, super.key, this.focusedId, this.onSelect});

  final List<HotelSummary> hotels;
  final String? focusedId;
  final ValueChanged<String>? onSelect;

  @override
  ConsumerState<HotelMap> createState() => _HotelMapState();
}

class _HotelMapState extends ConsumerState<HotelMap> {
  final _controller = MapController();
  // Тайлы с шлюза, на плотных экранах сразу `@2x` (один запрос вместо четырёх), WebP в 5 раз легче PNG.
  // Android/iOS: встроенный дисковый кэш flutter_map по Cache-Control шлюза (неделя); web — кэш браузера.
  // Провайдер на жизнь виджета: TileLayer освобождает его в dispose, общий экземпляр сломался бы.
  final _tiles = NetworkTileProvider();
  var _ready = false;

  @override
  void didUpdateWidget(HotelMap old) {
    super.didUpdateWidget(old);
    if (_ready && widget.hotels.isEmpty && old.hotels.isNotEmpty) {
      _controller.move(emptyMapCenter, 13);
    }
    final id = widget.focusedId;
    if (id == null || id == old.focusedId || !_ready) return;
    final h = widget.hotels.where((h) => h.id == id).firstOrNull;
    if (h == null) return;
    _controller.move(LatLng(h.lat.toDouble(), h.lon.toDouble()), _controller.camera.zoom);
  }

  @override
  Widget build(BuildContext context) {
    if (ref.watch(mapBackendProvider) == MapBackend.none) return const _NoMap();
    final points = [for (final h in widget.hotels) LatLng(h.lat.toDouble(), h.lon.toDouble())];
    return Semantics(
      label: 'Карта: ${widget.hotels.length} отелей',
      child: FlutterMap(
        mapController: _controller,
        options: MapOptions(
          initialCenter: emptyMapCenter,
          initialZoom: 13,
          minZoom: 10,
          maxZoom: 19,
          cameraConstraint: CameraConstraint.containCenter(
            bounds: LatLngBounds(const LatLng(41.20, 1.90), const LatLng(41.60, 2.40)),
          ),
          initialCameraFit: points.length > 1
              ? CameraFit.coordinates(
                  coordinates: points,
                  padding: const EdgeInsets.all(64),
                  maxZoom: 15,
                )
              : null,
          backgroundColor: Palette.page,
          onMapReady: () => _ready = true,
        ),
        children: [
          TileLayer(
            urlTemplate: basemapUrl(pageOrigin: kIsWeb ? Uri.base : null),
            retinaMode: RetinaMode.isHighDensity(context),
            userAgentPackageName: 'ru.odin.odin_app',
            tileProvider: _tiles,
            maxNativeZoom: 18,
          ),
          HotelPins(hotels: widget.hotels, focusedId: widget.focusedId, onSelect: widget.onSelect),
          const MapAttribution(),
        ],
      ),
    );
  }
}

class _NoMap extends StatelessWidget {
  const _NoMap();

  @override
  Widget build(BuildContext context) =>
      const ColoredBox(color: Palette.line, child: SizedBox.expand());
}
