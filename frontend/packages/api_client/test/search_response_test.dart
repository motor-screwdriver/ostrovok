import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for SearchResponse
void main() {
  final instance = SearchResponseBuilder();
  // TODO add properties to the builder and call build()

  group(SearchResponse, () {
    // String queryId
    test('to test the property `queryId`', () async {
      // TODO
    });

    // String query
    test('to test the property `query`', () async {
      // TODO
    });

    // ParsedQuery parsed
    test('to test the property `parsed`', () async {
      // TODO
    });

    // BuiltList<SearchResult> results
    test('to test the property `results`', () async {
      // TODO
    });

    // Нет совпавших условий либо ещё не проверен явный жёсткий фильтр; отдельная группа
    // BuiltList<SearchResult> needsVerification
    test('to test the property `needsVerification`', () async {
      // TODO
    });

    // BuiltList<PendingFeature> pendingFeatures
    test('to test the property `pendingFeatures`', () async {
      // TODO
    });

    // Что работало в деградации (llm, mcp:noise, ...)
    // BuiltList<String> degraded
    test('to test the property `degraded`', () async {
      // TODO
    });

  });
}
