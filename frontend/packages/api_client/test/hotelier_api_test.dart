import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for HotelierApi
void main() {
  final instance = OdinApi().getHotelierApi();

  group(HotelierApi, () {
    //Future<HotelierQuestion> answerQuestion(String questionId, HotelierAnswer hotelierAnswer) async
    test('test answerQuestion', () async {
      // TODO
    });

    // Паспорт отельера — готовность данных и упущенные запросы гостей
    //
    //Future<HotelierPassport> getPassport(String hotelId) async
    test('test getPassport', () async {
      // TODO
    });

    //Future<HotelierQuestion> getQuestion(String questionId) async
    test('test getQuestion', () async {
      // TODO
    });

    // Что система знает об отеле
    //
    //Future<BuiltList<FeatureValueView>> listFacts(String hotelId) async
    test('test listFacts', () async {
      // TODO
    });

    // Отели для выбора в демо-кабинете (с числом открытых вопросов)
    //
    //Future<BuiltList<HotelierHotel>> listHotelierHotels() async
    test('test listHotelierHotels', () async {
      // TODO
    });

    //Future<BuiltList<HotelierQuestion>> listQuestions(String hotelId, { String status }) async
    test('test listQuestions', () async {
      // TODO
    });

    // Отельер подтверждает или исправляет значение (становится наблюдением hotelier)
    //
    //Future<Accepted> reviewFact(String hotelId, String featureCode, FactReview factReview) async
    test('test reviewFact', () async {
      // TODO
    });

  });
}
