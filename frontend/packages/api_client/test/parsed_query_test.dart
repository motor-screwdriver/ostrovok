import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for ParsedQuery
void main() {
  final instance = ParsedQueryBuilder();
  // TODO add properties to the builder and call build()

  group(ParsedQuery, () {
    // BuiltList<Condition> must
    test('to test the property `must`', () async {
      // TODO
    });

    // BuiltList<Condition> nice
    test('to test the property `nice`', () async {
      // TODO
    });

    // Код района/квартала из /locations
    // String location
    test('to test the property `location`', () async {
      // TODO
    });

    // Части запроса, которые не легли в каталог
    // BuiltList<String> unmapped
    test('to test the property `unmapped`', () async {
      // TODO
    });

    // Ограничение на юниты для признаков уровня фасада: «с 5 этажа, западная сторона». Нумерация этажей — как в Unit.floor_from/floor_to (0 — первый уровень над улицей)
    // UnitFilter unitFilter
    test('to test the property `unitFilter`', () async {
      // TODO
    });

    // String parsedBy
    test('to test the property `parsedBy`', () async {
      // TODO
    });

  });
}
