import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for FeatureSpecValueSchema
void main() {
  final instance = FeatureSpecValueSchemaBuilder();
  // TODO add properties to the builder and call build()

  group(FeatureSpecValueSchema, () {
    // String type
    test('to test the property `type`', () async {
      // TODO
    });

    // Единицы: m, min, dB, µg/m3, °C, floors, ...
    // String unit
    test('to test the property `unit`', () async {
      // TODO
    });

    // BuiltList<String> enumValues
    test('to test the property `enumValues`', () async {
      // TODO
    });

    // Допустимое расхождение источников (для чисел)
    // num tolerance (default value: 0)
    test('to test the property `tolerance`', () async {
      // TODO
    });

    // bool higherIsBetter
    test('to test the property `higherIsBetter`', () async {
      // TODO
    });

    // JSON Schema для details
    // BuiltMap<String, JsonObject> detailsSchema
    test('to test the property `detailsSchema`', () async {
      // TODO
    });

  });
}
