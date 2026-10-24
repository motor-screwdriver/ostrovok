import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for SearchApi
void main() {
  final instance = OdinApi().getSearchApi();

  group(SearchApi, () {
    // Районы и кварталы региона (enum для Query Understanding)
    //
    //Future<BuiltList<Location>> listLocations() async
    test('test listLocations', () async {
      // TODO
    });

    // Поиск свободным текстом
    //
    //Future<SearchResponse> search(SearchRequest searchRequest) async
    test('test search', () async {
      // TODO
    });

  });
}
