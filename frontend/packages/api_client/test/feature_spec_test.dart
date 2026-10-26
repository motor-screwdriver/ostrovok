import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for FeatureSpec
void main() {
  final instance = FeatureSpecBuilder();
  // TODO add properties to the builder and call build()

  group(FeatureSpec, () {
    // String code
    test('to test the property `code`', () async {
      // TODO
    });

    // String titleRu
    test('to test the property `titleRu`', () async {
      // TODO
    });

    // Естественный язык — его читает агент сбора
    // String descriptionRu
    test('to test the property `descriptionRu`', () async {
      // TODO
    });

    // String group
    test('to test the property `group`', () async {
      // TODO
    });

    // FeatureSpecValueSchema valueSchema
    test('to test the property `valueSchema`', () async {
      // TODO
    });

    // String level
    test('to test the property `level`', () async {
      // TODO
    });

    // int ttlDays
    test('to test the property `ttlDays`', () async {
      // TODO
    });

    // BuiltList<FeatureSpecToolHintsInner> toolHints
    test('to test the property `toolHints`', () async {
      // TODO
    });

    // FeatureSpecAskHotelier askHotelier
    test('to test the property `askHotelier`', () async {
      // TODO
    });

    // BuiltList<String> compositeOf
    test('to test the property `compositeOf`', () async {
      // TODO
    });

    // FeatureSpecQuery query
    test('to test the property `query`', () async {
      // TODO
    });

    // О возможном дискомфорте: показываем в «Что стоит знать», даже если не спрашивали
    // bool attention (default value: false)
    test('to test the property `attention`', () async {
      // TODO
    });

    // String status (default value: 'stable')
    test('to test the property `status`', () async {
      // TODO
    });

    // String createdBy (default value: 'seed')
    test('to test the property `createdBy`', () async {
      // TODO
    });

    // int version (default value: 1)
    test('to test the property `version`', () async {
      // TODO
    });

  });
}
