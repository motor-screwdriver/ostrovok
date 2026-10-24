import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/facade.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';

/// Стороны света по часовой стрелке от севера.
const sideOrder = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];

enum CompassLayer {
  sea('sea_view', 'Море', Icons.water_rounded),
  sunset('sunset_view', 'Закат', Icons.wb_twilight_rounded),
  quiet('quiet_side', 'Тишина', Icons.volume_off_rounded);

  const CompassLayer(this.code, this.label, this.icon);
  final String code;
  final String label;
  final IconData icon;
}

/// Фасад на одной стороне света и его признаки по коду.
class SideData {
  const SideData(this.side, this.unit, this.features);

  final String side;
  final Unit unit;
  final Map<String, FeatureValueView> features;

  FeatureValueView? of(CompassLayer l) => features[l.code];
}

Map<String, SideData> buildSides(List<Unit> units, List<FeatureValueView> features) => {
  // Только фасады: у номеров (room) тоже есть сторона, но значения вида/шума считаются на фасаде.
  for (final u in units)
    if (u.level == UnitLevelEnum.facade && u.facadeSide != null)
      u.facadeSide!.name: SideData(u.facadeSide!.name, u, {
        for (final f in features)
          if (f.unitId == u.id) f.featureCode: f,
      }),
};

/// Короткое значение слоя на стороне: «есть, с 3-го этажа», «шумно, 58 дБ».
String layerValue(CompassLayer l, FeatureValueView? v) {
  if (v == null || isUnknown(v)) return 'нет данных';
  final d = plain(v.details);
  final yes = v.value!.value == true;
  final from = d['from_floor'];
  final floor = from is num && from > 0 ? ', с ${from.round()}-го этажа' : '';
  final db = d['db'] is num ? ', ${formatNumber(d['db']! as num)} дБ' : '';
  return switch (l) {
    CompassLayer.quiet => '${yes ? 'тихо' : 'шумно'}$db',
    _ => yes ? 'есть$floor' : 'нет',
  };
}

num _score(CompassLayer l, FeatureValueView v) {
  final d = plain(v.details);
  return switch (l) {
    CompassLayer.sea => d['share'] is num ? d['share']! as num : 0,
    CompassLayer.sunset => -(d['from_floor'] is num ? d['from_floor']! as num : 99),
    CompassLayer.quiet => -(d['db'] is num ? d['db']! as num : 99),
  };
}

/// Лучшая сторона для слоя; нет подходящей — первая с фасадом.
String? bestSide(CompassLayer l, Map<String, SideData> sides) {
  final good = <(String, num)>[
    for (final s in sideOrder)
      if (sides[s]?.of(l) case final v? when !isUnknown(v) && v.value!.value == true)
        (s, _score(l, v)),
  ];
  if (good.isEmpty) return sideOrder.where(sides.containsKey).firstOrNull;
  return (good..sort((a, b) => b.$2.compareTo(a.$2))).first.$1;
}

/// Фраза для скринридера по стороне.
String sideSpoken(SideData s) {
  final floors = floorRange(s.unit);
  final parts = [for (final l in CompassLayer.values) '${l.label}: ${layerValue(l, s.of(l))}'];
  return '${sideLabel(s.side)}: ${parts.join('; ')}${floors == null ? '' : '; $floors'}';
}

/// Слой и сторона, с которых открывается компас: наблюдение из `?obs=`, иначе первый слой,
/// где есть сторона с положительным значением (не «Закат: нет» на случайной стороне).
({CompassLayer layer, String? side}) initialCompass(Map<String, SideData> sides, Set<String> obs) {
  if (obs.isNotEmpty) {
    for (final s in sideOrder) {
      for (final l in CompassLayer.values) {
        final v = sides[s]?.of(l);
        if (v != null && !isUnknown(v) && v.value!.value == true && _touches(v, obs)) {
          return (layer: l, side: s);
        }
      }
    }
  }
  for (final l in CompassLayer.values) {
    final side = bestSide(l, sides);
    final v = side == null ? null : sides[side]?.of(l);
    if (v != null && !isUnknown(v) && v.value!.value == true) return (layer: l, side: side);
  }
  return (layer: CompassLayer.sea, side: bestSide(CompassLayer.sea, sides));
}

bool _touches(FeatureValueView v, Set<String> obs) =>
    v.observationIds.any(obs.contains) || v.observations.any((o) => obs.contains(o.id));
