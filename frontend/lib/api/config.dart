/// Адреса из --dart-define. Приложение ходит в один шлюз (nginx web, в проде — за Caddy): /api, /basemap, /media.
///
/// API_BASE_URL: адрес шлюза, по умолчанию http://localhost:8080 (`make demo`); `/` — тот же origin,
/// что у страницы (web-сборка). Подложка и фото — относительные пути от него же, поэтому мобильному приложению
/// достаточно одного адреса, как и web.
/// BASEMAP_URL: шаблон растровой подложки (tileserver-gl за шлюзом); `{r}` — `@2x` на плотных экранах.
library;

const _apiBase = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:8080');
const _basemap = String.fromEnvironment(
  'BASEMAP_URL',
  defaultValue: '/basemap/styles/light/{z}/{x}/{y}{r}.webp',
);

/// [pageOrigin] — Uri.base страницы (в web) или null на mobile.
String apiBaseUrl({Uri? pageOrigin}) {
  if (_apiBase != '/') return _apiBase;
  return pageOrigin == null ? 'http://localhost:8080' : pageOrigin.origin;
}

/// Относительный путь (`/media/...`, `/basemap/...`) → абсолютный URL шлюза; абсолютный — как есть.
String gatewayUrl(String pathOrUrl, {Uri? pageOrigin}) {
  if (pathOrUrl.startsWith('http://') || pathOrUrl.startsWith('https://')) return pathOrUrl;
  return Uri.parse(apiBaseUrl(pageOrigin: pageOrigin)).resolve(pathOrUrl).toString();
}

/// Шаблон растровой подложки. `{z}/{x}/{y}` не URL-кодируем: собираем строкой от origin шлюза.
String basemapUrl({Uri? pageOrigin}) {
  if (_basemap.startsWith('http')) return _basemap;
  return '${Uri.parse(apiBaseUrl(pageOrigin: pageOrigin)).origin}$_basemap';
}
