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

    // Обновление выдачи в течение 10 минут без QU, MCP и постановки задач
    //
    //Future<SearchResponse> refreshSearch(String queryId) async
    test('test refreshSearch', () async {
      // TODO
    });

    // Поиск свободным текстом
    //
    //Future<SearchResponse> search(SearchRequest searchRequest) async
    test('test search', () async {
      // TODO
    });

    // Выдача для ленты (рилсов)
    //
    // Тот же поиск свободным текстом, но каждый отель несёт медиа: короткое видео (когда оно есть) или до 10 фотографий для слайдшоу.
    //
    //Future<ReelsResponse> searchReels(SearchRequest searchRequest) async
    test('test searchReels', () async {
      // TODO
    });

  });
}
