/// Человеческие названия кодов источников, методов, групп и сторон света.
library;

const _sources = {
  'bcn_noise_map': 'Карта шума Барселоны',
  'tourism_registry': 'Реестр туризма Каталонии',
  'bcn_hotels': 'Реестр отелей Барселоны',
  'osm': 'OpenStreetMap',
  'overture': 'Overture',
  'dsm_view': 'Модель высот зданий',
  'graphhopper': 'GraphHopper',
  'xvpca': 'Сеть мониторинга воздуха XVPCA',
  'openaq': 'OpenAQ',
  'open_meteo': 'Open-Meteo',
  'hotelier': 'Отельер',
  'catastro': 'Кадастр Испании',
  'wikidata': 'Wikidata',
  'open_data_bcn': 'Open Data BCN',
  'eea_bathing': 'EEA: качество воды',
  'bicing_gbfs': 'Bicing',
  'hotel_website': 'Сайт отеля',
  'ostrovok': 'Островок',
  'wikimedia_nearby': 'Вид рядом с отелем (Commons)',
  'wikimedia_commons': 'Wikimedia Commons',
  'llm_composite': 'Сочетание фактов',
  'rules_composite': 'Сочетание фактов',
  'dsm_raster': 'Модель высот зданий и рельефа',
  'astral+dsm_raster': 'Солнце и модель высот',
  'osm_noise_proxy': 'Оценка шума по OpenStreetMap',
  'bcn_opendata': 'Open Data BCN',
  'generalitat_beaches': 'Пляжи Каталонии (Generalitat)',
  'hotel_website_keywords': 'Сайт отеля',
  'hotel_website_quote': 'Сайт отеля',
  'ookla': 'Ookla Speedtest',
  'open_meteo_archive': 'Open-Meteo: архив погоды',
  'open_meteo_marine': 'Open-Meteo: море',
  'open_meteo_cams': 'Open-Meteo: воздух (CAMS)',
  'otp': 'OpenTripPlanner',
  'port_barcelona': 'Порт Барселоны',
  'commons': 'Wikimedia Commons',
};

/// Как источник проверен независимо (data/labels/noise_check.md, review_noise.md, report.md).
const _checks = {
  'bcn_noise_map':
      'Проверено: с датчиками шума города расходится в среднем на 3 дБ, '
      'а у громких по карте отелей гости в 2,3 раза чаще жалуются на шум улицы',
  'osm_noise_proxy':
      'Грубая оценка: на датчиках города ошибается в среднем на 7 дБ, поэтому весит меньше карты',
  'dsm_raster': 'Проверено: вид на море совпал с карточками Островка у 12 из 16 отелей',
  'tourism_registry': 'Проверено: звёзды совпали с Островком у 162 из 164 отелей',
};

const _methods = {
  'geo_compute': 'расчёт по карте',
  'official_dataset': 'открытые данные',
  'osm_tag': 'OpenStreetMap',
  'text_extract': 'из описания',
  'hotelier': 'ответ отельера',
  'composite': 'сочетание фактов',
};

const _groups = {
  'view_light': 'Вид и свет',
  'noise': 'Шум и спокойствие',
  'access': 'Доступность',
  'night_family': 'Ночь и семья',
  'environment': 'Среда',
  'connectivity': 'Связь',
  'building': 'Здание',
  'hotelier': 'Со слов отельера',
  'composite': 'Сочетания условий',
};

/// Порядок групп на экране отеля.
const groupOrder = [
  'view_light', 'noise', 'access', 'environment', 'night_family', //
  'connectivity', 'building', 'hotelier', 'composite',
];

const _sides = {
  'N': 'север',
  'NE': 'северо-восток',
  'E': 'восток',
  'SE': 'юго-восток',
  'S': 'юг',
  'SW': 'юго-запад',
  'W': 'запад',
  'NW': 'северо-запад',
};

/// Имена enum из сгенерированного клиента приходят в camelCase (`geoCompute`), коды — в snake_case.
String snake(String s) => s
    .replaceAllMapped(RegExp('[A-Z]'), (m) => '_${m[0]!.toLowerCase()}')
    .replaceAll(RegExp(r'_$'), '');

String sourceLabel(String code) => _sources[snake(code)] ?? code;
String? sourceCheck(String code) => _checks[snake(code)];
String methodLabel(String code) => _methods[snake(code)] ?? code;
String groupLabel(String code) => _groups[snake(code)] ?? code;
String sideLabel(String code) => _sides[code] ?? code;

const _facades = {
  'N': 'северный фасад',
  'NE': 'северо-восточный фасад',
  'E': 'восточный фасад',
  'SE': 'юго-восточный фасад',
  'S': 'южный фасад',
  'SW': 'юго-западный фасад',
  'W': 'западный фасад',
  'NW': 'северо-западный фасад',
};

/// «западный фасад»; аббревиатура «З фасад» читалась как «3 фасад».
String facadeLabel(String code) => _facades[code] ?? code;

const _sidesShort = {
  'N': 'С',
  'NE': 'СВ',
  'E': 'В',
  'SE': 'ЮВ',
  'S': 'Ю',
  'SW': 'ЮЗ',
  'W': 'З',
  'NW': 'СЗ',
};

String sideShort(String code) => _sidesShort[code] ?? code;
