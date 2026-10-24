import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for FeatureSpecToolHintsInner
void main() {
  final instance = FeatureSpecToolHintsInnerBuilder();
  // TODO add properties to the builder and call build()

  group(FeatureSpecToolHintsInner, () {
    // server.tool из contracts/mcp-tools.yaml, напр. geo.nearest
    // String tool
    test('to test the property `tool`', () async {
      // TODO
    });

    // Параметры; {unit_id}, {hotel_id} подставляются
    // BuiltMap<String, JsonObject> args
    test('to test the property `args`', () async {
      // TODO
    });

    // Путь к скаляру в ответе, напр. result.distance_m
    // String valuePath
    test('to test the property `valuePath`', () async {
      // TODO
    });

    // Поля details из ответа
    // BuiltMap<String, String> detailsPaths
    test('to test the property `detailsPaths`', () async {
      // TODO
    });

    // Имя детерминированного преобразования, напр. lte:500
    // String transform
    test('to test the property `transform`', () async {
      // TODO
    });

    // FeatureSpecToolHintsInnerIfNone ifNone
    test('to test the property `ifNone`', () async {
      // TODO
    });

    // String note
    test('to test the property `note`', () async {
      // TODO
    });

  });
}
