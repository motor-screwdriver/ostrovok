import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for HotelierApi
void main() {
  final instance = OdinApi().getHotelierApi();

  group(HotelierApi, () {
    //Future<HotelierQuestion> answerQuestion(String questionId, HotelierAnswer hotelierAnswer, { String xHotelierToken }) async
    test('test answerQuestion', () async {
      // TODO
    });

    // Паспорт отельера — готовность данных и упущенные запросы гостей
    //
    //Future<HotelierPassport> getPassport(String hotelId, { String xHotelierToken }) async
    test('test getPassport', () async {
      // TODO
    });

    //Future<HotelierQuestion> getQuestion(String questionId, { String xHotelierToken }) async
    test('test getQuestion', () async {
      // TODO
    });

    // Стороны здания и номера на них (форма «номера по сторонам»)
    //
    //Future<RoomSides> getRooms(String hotelId, { String xHotelierToken }) async
    test('test getRooms', () async {
      // TODO
    });

    // Что система знает об отеле
    //
    //Future<BuiltList<FeatureValueView>> listFacts(String hotelId, { String xHotelierToken }) async
    test('test listFacts', () async {
      // TODO
    });

    // Отели для выбора в демо-кабинете (с числом открытых вопросов)
    //
    //Future<BuiltList<HotelierHotel>> listHotelierHotels() async
    test('test listHotelierHotels', () async {
      // TODO
    });

    //Future<BuiltList<HotelierQuestion>> listQuestions(String hotelId, { String xHotelierToken, String status }) async
    test('test listQuestions', () async {
      // TODO
    });

    // Отельер подтверждает или исправляет значение (становится наблюдением hotelier)
    //
    //Future<Accepted> reviewFact(String hotelId, String featureCode, FactReview factReview, { String xHotelierToken }) async
    test('test reviewFact', () async {
      // TODO
    });

    // Отельер указывает номера всех сторон разом («501–510, 601–612»). Воркер (задача rooms_form) создаёт юниты-номера: каждый наследует значения своего фасада (вид — только с этажа, с которого он виден). Пустая сторона пропускается.
    //
    //Future<Accepted> submitRooms(String hotelId, RoomsForm roomsForm, { String xHotelierToken }) async
    test('test submitRooms', () async {
      // TODO
    });

  });
}
