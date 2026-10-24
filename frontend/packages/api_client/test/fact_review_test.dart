import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for FactReview
void main() {
  final instance = FactReviewBuilder();
  // TODO add properties to the builder and call build()

  group(FactReview, () {
    // String action
    test('to test the property `action`', () async {
      // TODO
    });

    // String unitId
    test('to test the property `unitId`', () async {
      // TODO
    });

    // version из FeatureValue; не совпало -> 409
    // int expectedVersion
    test('to test the property `expectedVersion`', () async {
      // TODO
    });

    // Скаляр значения признака (bool | number | string) или null
    // JsonObject value
    test('to test the property `value`', () async {
      // TODO
    });

    // Исправление свободным текстом (разберёт агент)
    // String text
    test('to test the property `text`', () async {
      // TODO
    });

  });
}
