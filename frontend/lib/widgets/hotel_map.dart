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
import 'package:vector_map_tiles/vector_map_tiles.dart';
import 'package:vector_map_tiles_pmtiles/vector_map_tiles_pmtiles.dart';

/// Подложка карты: векторная из PMTiles региона, растровая из basemap или без карты (тесты).
enum MapBackend { vector, raster, none }

/// MAP_BACKEND=vector включает PMTiles прямо во Flutter (в headless-Chrome не отрисовался).
/// По умолчанию — растр из того же PMTiles, отрисованный tileserver-gl (сервис basemap): офлайн, без ключей.
const _backend = String.fromEnvironment('MAP_BACKEND', defaultValue: 'raster');

final mapBackendProvider = Provider<MapBackend>(
  (ref) => _backend == 'vector' ? MapBackend.vector : MapBackend.raster,
);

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
  Future<PmTilesVectorTileProvider>? _provider;
  var _vectorFailed = false;
  var _ready = false;

  @override
  void initState() {
    super.initState();
    if (ref.read(mapBackendProvider) == MapBackend.vector) {
      _provider = PmTilesVectorTileProvider.fromSource(
        tilesUrl(pageOrigin: kIsWeb ? Uri.base : null),
      );
    }
  }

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
    final backend = ref.watch(mapBackendProvider);
    if (backend == MapBackend.none) return const _NoMap();
    final points = [for (final h in widget.hotels) LatLng(h.lat.toDouble(), h.lon.toDouble())];
    return Semantics(
      label: 'Карта: ${widget.hotels.length} отелей',
      child: FlutterMap(
        mapController: _controller,
        options: MapOptions(
          initialCenter: emptyMapCenter,
          initialZoom: 13,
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
          ..._base(context, backend),
          HotelPins(hotels: widget.hotels, focusedId: widget.focusedId, onSelect: widget.onSelect),
          MapAttribution(vector: backend == MapBackend.vector && !_vectorFailed),
        ],
      ),
    );
  }

  List<Widget> _base(BuildContext context, MapBackend backend) {
    final raster = TileLayer(
      urlTemplate: basemapUrl(pageOrigin: kIsWeb ? Uri.base : null),
      retinaMode: RetinaMode.isHighDensity(context),
      userAgentPackageName: 'ru.odin.odin_app',
    );
    if (backend == MapBackend.raster || _vectorFailed || _provider == null) return [raster];
    return [
      FutureBuilder<PmTilesVectorTileProvider>(
        future: _provider,
        builder: (context, snap) {
          if (snap.hasError) {
            WidgetsBinding.instance.addPostFrameCallback((_) {
              if (mounted) setState(() => _vectorFailed = true);
            });
            return raster;
          }
          if (!snap.hasData) return const SizedBox.shrink();
          return VectorTileLayer(
            theme: ProtomapsThemes.lightV4(),
            tileProviders: TileProviders({'protomaps': snap.data!}),
            fileCacheTtl: Duration.zero,
          );
        },
      ),
    ];
  }
}

class _NoMap extends StatelessWidget {
  const _NoMap();

  @override
  Widget build(BuildContext context) =>
      const ColoredBox(color: Palette.line, child: SizedBox.expand());
}
