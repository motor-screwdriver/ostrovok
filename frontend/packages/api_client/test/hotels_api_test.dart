import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for HotelsApi
void main() {
  final instance = OdinApi().getHotelsApi();

  group(HotelsApi, () {
    // Агент по отелю: ответ на вопрос гостя по фактам карточки (LLM, фолбэк на данные)
    //
    //Future<HotelAskResponse> askHotel(String hotelId, HotelAskRequest hotelAskRequest) async
    test('test askHotel', () async {
      // TODO
    });

    //Future<CompareResponse> compareHotels(String ids) async
    test('test compareHotels', () async {
      // TODO
    });

    //Future<HotelDetail> getHotel(String hotelId) async
    test('test getHotel', () async {
      // TODO
    });

    // Какой номер просить: сторона здания и этаж под пожелания + готовая просьба на ресепшен (EN/ES/RU)
    //
    //Future<RoomRequest> getRoomRequest(String hotelId, { String codes }) async
    test('test getRoomRequest', () async {
      // TODO
    });

    //Future<BuiltList<HotelSummary>> listHotels({ int limit, int offset }) async
    test('test listHotels', () async {
      // TODO
    });

    //Future<BuiltList<Observation>> listObservations(String hotelId, { String featureCode, int limit, int offset }) async
    test('test listObservations', () async {
      // TODO
    });

  });
}
