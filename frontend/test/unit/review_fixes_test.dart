// Единицы по-русски, месяцы через новый год, «только различия» по округлённому, разведение меток.
// Ловит: «3,0 km2», «Светлый номер 0,0», «дек, янв» вместо «дек — янв», 0,4/0,4 как различие, налезающие метки.
import 'package:built_value/json_object.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/compare/compare_cell.dart';
import 'package:odin_app/features/hotel/compass_model.dart';
import 'package:odin_app/features/hotelier/question_card.dart';
import 'package:odin_app/widgets/map_pins.dart';

import '../support/fixtures.dart';

void main() {
  _formatTests();
  _otherTests();
}

void _formatTests() {
  test('test_format_units_are_russian_for_every_numeric_feature', () {
    expect(formatValue(3.0, unit: 'km2'), '3 км²');
    expect(formatValue(0.708, code: 'daylight'), '71 % неба');
    expect(formatValue(70, code: 'events_on_dates'), '70 событий');
    expect(formatValue(5, code: 'warm_sea_months'), '5 месяцев');
    expect(formatValue(44, code: 'floors'), '44 этажа');
    expect(formatValue(2, code: 'bike_share_nearby'), '2 станции');
    expect(formatValue(1993, code: 'year_built'), '1993');
    expect(featureTitle('Тёплое море: месяцев'), 'Тёплое море');
    expect(plural(21, ('день', 'дня', 'дней')), '21 день');
    expect(plural(12, ('день', 'дня', 'дней')), '12 дней');
  });

  test('test_format_months_wraps_over_new_year', () {
    expect(formatMonths([9, 10, 11, 12, 1, 2, 3, 4]), 'сен — апр');
    expect(formatMonths([12, 1]), 'янв, дек');
    expect(formatMonths(List.generate(12, (i) => i + 1)), 'круглый год');
  });

  test('test_facade_label_is_full_word_not_ambiguous_letter', () {
    expect(facadeLabel('W'), 'западный фасад');
    expect(facadeLabel('SE'), 'юго-восточный фасад');
  });
}

void _otherTests() {
  test('test_compare_only_differences_uses_rounded_values', () {
    final close = _row(0.411, 0.434, differs: true);
    final far = _row(0.2, 0.9, differs: true);
    final json = _row(1, 1, differs: false);
    expect(differsOnScreen(close), isTrue); // 41 % и 43 % неба — видно
    expect(differsOnScreen(far), isTrue);
    expect(differsOnScreen(json), isFalse);
    expect(differsOnScreen(_row(0.411, 0.4112, differs: true)), isFalse);
  });

  test('test_compass_opens_on_side_where_feature_was_found', () {
    final detail = fixtureOne<HotelDetail>('hotel_detail.json');
    final sides = buildSides(detail.units.toList(), detail.features.toList());
    final init = initialCompass(sides, const {});
    expect(sides[init.side]?.of(init.layer)?.value?.value, true);
  });

  test('test_spread_points_separates_overlapping_pins', () {
    const same = [Offset(100, 100), Offset(100, 100), Offset(100, 100)];
    final s = spreadPoints(same);
    final placed = [for (var i = 0; i < 3; i++) same[i] + s[i]];
    expect(s.first, Offset.zero);
    for (var i = 0; i < 3; i++) {
      for (var j = i + 1; j < 3; j++) {
        final d = placed[i] - placed[j];
        expect(d.dx.abs() >= 36 || d.dy.abs() >= 30, isTrue);
      }
    }
  });

  test('test_question_unit_label_comes_from_quoted_text', () {
    final q = fixtureList<HotelierQuestion>(
      'hotelier_questions.json',
    ).firstWhere((q) => q.featureCode == 'quiet_side');
    expect(questionUnitLabel(q), 'западный фасад');
  });
}

CompareRow _row(num a, num b, {required bool differs}) => CompareRow(
  (r) => r
    ..featureCode = 'daylight'
    ..title = 'Светлый номер'
    ..differs = differs
    ..cells.addAll([
      for (final (i, v) in [a, b].indexed)
        CompareRowCellsInner(
          (c) => c
            ..hotelId = 'h$i'
            ..value = JsonObject(v)
            ..status = CompareRowCellsInnerStatusEnum.known
            ..confidence = 0.9,
        ),
    ]),
);
