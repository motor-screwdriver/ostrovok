import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for ErrorError
void main() {
  final instance = ErrorErrorBuilder();
  // TODO add properties to the builder and call build()

  group(ErrorError, () {
    // not_found | invalid_input | forbidden | version_conflict | unavailable | internal
    // String code
    test('to test the property `code`', () async {
      // TODO
    });

    // Понятный человеку текст без технических деталей
    // String message
    test('to test the property `message`', () async {
      // TODO
    });

    // String requestId
    test('to test the property `requestId`', () async {
      // TODO
    });

    // BuiltMap<String, JsonObject> details
    test('to test the property `details`', () async {
      // TODO
    });

  });
}
