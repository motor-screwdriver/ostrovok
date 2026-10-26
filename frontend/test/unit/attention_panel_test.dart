// Планка комфорта предупреждений «Что стоит знать»: заметен только дискомфорт —
// то же зеркало domain/scoring.compare, что у предупреждений в выдаче на бэкенде.
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/hotel/attention_panel.dart';

void main() {
  test('test_comfort_calm_mirrors_backend_compare', () {
    // «Стройка рядом: 0 строек» при плане lte 0 — спокойствие, предупреждением не считается
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.lte, 0, 0), isTrue);
    // «Подъём по дороге в отель: 78 м» при lte 30 — заметный дискомфорт
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.lte, 30, 78), isFalse);
    // gte: «вид из окна с N этажа» при gte 5 и значении 2 — заметно
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.gte, 5, 2), isFalse);
    // несравнимые типы — не предупреждение (unknown), как на бэкенде
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.lte, 30, '78'), isNull);
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.eq, true, 'широкая улица'), isNull);
    // eq по строкам без регистра
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.eq, 'низкая', 'Низкая'), isTrue);
    expect(calmValue(FeatureSpecQueryDefaultOpEnum.neq, 'узкая', 'широкая'), isTrue);
  });
}
