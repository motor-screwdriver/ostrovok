import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';

// tests for HotelierPassport
void main() {
  final instance = HotelierPassportBuilder();
  // TODO add properties to the builder and call build()

  group(HotelierPassport, () {
    // HotelierPassportReadiness readiness
    test('to test the property `readiness`', () async {
      // TODO
    });

    // Запросы гостей, где отель был в выдаче, но по условию у него нет данных
    // BuiltList<MissedQuery> missedQueries
    test('to test the property `missedQueries`', () async {
      // TODO
    });

    // Вопросы гостей в чате отеля, оставшиеся без фактов в карточке
    // BuiltList<ChatQuestion> chatQuestions
    test('to test the property `chatQuestions`', () async {
      // TODO
    });

  });
}
