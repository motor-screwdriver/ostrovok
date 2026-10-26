import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for SearchRequest
void main() {
  final instance = SearchRequestBuilder();
  // TODO add properties to the builder and call build()

  group(SearchRequest, () {
    // String query
    test('to test the property `query`', () async {
      // TODO
    });

    // int limit (default value: 15)
    test('to test the property `limit`', () async {
      // TODO
    });

    // Даты поездки. Влияют на «события рядом» (считаются на даты через MCP для лучших кандидатов; при сбое MCP — сохранённое значение и degraded mcp:city) и на сезонные признаки (море, закат, климат по месяцам поездки). Одна дата — поездка на один день.
    // Date dateFrom
    test('to test the property `dateFrom`', () async {
      // TODO
    });

    // Date dateTo
    test('to test the property `dateTo`', () async {
      // TODO
    });

    // false (по умолчанию) — непонятые части запроса возвращаются в pending_features со статусом proposed как предложение создать признак (создание — POST /features/request). true — поиск сам ставит задачи агенту нового признака.
    // bool createMissingFeatures (default value: false)
    test('to test the property `createMissingFeatures`', () async {
      // TODO
    });

  });
}
