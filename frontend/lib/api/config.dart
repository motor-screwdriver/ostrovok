/// Адреса API и тайлов из --dart-define.
///
/// API_BASE_URL: по умолчанию http://localhost:8000; `/` — тот же origin, что у страницы
/// (web-сборка за nginx, который проксирует /api/ на api:8000).
/// TILES_URL: адрес .pmtiles; относительный путь разрешается от origin API.
/// BASEMAP_URL: растровая подложка (tileserver-gl за nginx web: `/basemap/...`).
library;

const _apiBase = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:8000');
const _tiles = String.fromEnvironment('TILES_URL', defaultValue: '/tiles/barcelona.pmtiles');
const _basemap = String.fromEnvironment(
  'BASEMAP_URL',
  defaultValue: '/basemap/styles/light/{z}/{x}/{y}.png',
);

/// [pageOrigin] — Uri.base страницы (в web) или null на mobile.
String apiBaseUrl({Uri? pageOrigin}) {
  if (_apiBase != '/') return _apiBase;
  return pageOrigin == null ? 'http://localhost:8000' : pageOrigin.origin;
}

String tilesUrl({Uri? pageOrigin}) {
  if (_tiles.startsWith('http')) return _tiles;
  return Uri.parse(apiBaseUrl(pageOrigin: pageOrigin)).resolve(_tiles).toString();
}

/// Шаблон растровой подложки. Web — тот же origin; mobile — nginx web на :8080 того же хоста, что API.
// ponytail: порт 8080 зашит под compose; другой — через --dart-define=BASEMAP_URL.
String basemapUrl({Uri? pageOrigin}) {
  if (_basemap.startsWith('http')) return _basemap;
  final base = pageOrigin?.origin ?? Uri.parse(apiBaseUrl()).replace(port: 8080).origin;
  return '$base$_basemap';
}
