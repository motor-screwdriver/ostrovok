import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/verification.dart';

/// Значение признака для людей: «да · с 5-го этажа · апр — авг», «38 EAQI · удовлетворительно».
String valueText(FeatureValueView v) {
  final value = v.value?.value;
  if ((v.status == FeatureValueStatusEnum.unknown && !isAttested(v)) || value == null) {
    return 'нет данных';
  }
  final d = plain(v.details);
  final parts = detailParts(d);
  final head = hidesQuantity(d) ? null : formatValue(value, unit: v.valueUnit, code: v.featureCode);
  // Для «да/нет» подробности важнее, чем голое «да», но «нет» всегда оставляем.
  return [if (head != null) head, ...parts].join(' · ');
}

/// Уверенность 0 у «неизвестно» шкалой не рисуем.
bool hasConfidence(FeatureValueView v) => v.status != FeatureValueStatusEnum.unknown;
