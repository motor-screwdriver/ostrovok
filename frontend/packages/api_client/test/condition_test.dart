import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for Condition
void main() {
  final instance = ConditionBuilder();
  // TODO add properties to the builder and call build()

  group(Condition, () {
    // String featureCode
    test('to test the property `featureCode`', () async {
      // TODO
    });

    // String op
    test('to test the property `op`', () async {
      // TODO
    });

    // Скаляр значения признака (bool | number | string) или null
    // JsonObject value
    test('to test the property `value`', () async {
      // TODO
    });

    // Сравнивать не скаляр, а details[detail] (напр. pets_allowed.max_weight_kg >= 10)
    // String detail
    test('to test the property `detail`', () async {
      // TODO
    });

    // Для op=in
    // BuiltList<String> values
    test('to test the property `values`', () async {
      // TODO
    });

    // Фрагмент запроса, из которого взято условие
    // String sourceText
    test('to test the property `sourceText`', () async {
      // TODO
    });

    // Явное жёсткое ограничение; остальные must влияют на важность
    // bool hard (default value: false)
    test('to test the property `hard`', () async {
      // TODO
    });

    // Группа альтернатив («бассейн или завтрак»): условия с одним group (в одном списке must/nice) — достаточно выполнить любое. Старые клиенты без поддержки читают их как обычные условия.
    // String group
    test('to test the property `group`', () async {
      // TODO
    });

  });
}
