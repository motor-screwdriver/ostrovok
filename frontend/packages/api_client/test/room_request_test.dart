import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for RoomRequest
void main() {
  final instance = RoomRequestBuilder();
  // TODO add properties to the builder and call build()

  group(RoomRequest, () {
    // false — ни одна сторона не подтверждает пожелания
    // bool available
    test('to test the property `available`', () async {
      // TODO
    });

    // String side
    test('to test the property `side`', () async {
      // TODO
    });

    // num azimuthDeg
    test('to test the property `azimuthDeg`', () async {
      // TODO
    });

    // Этаж не ниже (0 — первый); null — этаж не важен
    // int minFloor
    test('to test the property `minFloor`', () async {
      // TODO
    });

    // BuiltList<RoomRequestWishesInner> wishes
    test('to test the property `wishes`', () async {
      // TODO
    });

    // Запрошенные признаки, которых у этой стороны нет или они не подтверждены
    // BuiltList<String> missing
    test('to test the property `missing`', () async {
      // TODO
    });

    // Просьба на ресепшен: en, es, ru
    // BuiltMap<String, String> texts
    test('to test the property `texts`', () async {
      // TODO
    });

  });
}
