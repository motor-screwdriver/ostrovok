import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';

final hotelierHotelsProvider = FutureProvider<List<HotelierHotel>>((ref) async {
  final r = await ref.watch(apiProvider).getHotelierApi().listHotelierHotels();
  return r.data!.toList();
});

final questionsProvider = FutureProvider.family<List<HotelierQuestion>, String>((
  ref,
  hotelId,
) async {
  final r = await ref.watch(apiProvider).getHotelierApi().listQuestions(hotelId: hotelId);
  return r.data!.toList();
});

final factsProvider = FutureProvider.family<List<FeatureValueView>, String>((ref, hotelId) async {
  final r = await ref.watch(apiProvider).getHotelierApi().listFacts(hotelId: hotelId);
  return r.data!.toList();
});

/// Паспорт: готовность данных и запросы, по которым у отеля нет данных.
final passportProvider = FutureProvider.family<HotelierPassport, String>((ref, hotelId) async {
  final r = await ref.watch(apiProvider).getHotelierApi().getPassport(hotelId: hotelId);
  return r.data!;
});

/// Активная вкладка кабинета: вкладка «Паспорт» переключает её программно.
class CabinetTab extends Notifier<int> {
  @override
  int build() => 0;

  int get tab => state;
  set tab(int tab) => state = tab;
}

final cabinetTabProvider = NotifierProvider<CabinetTab, int>(CabinetTab.new);

/// Ответ на вопрос: отправка и поллинг, пока агент раскладывает текст по полям (parsing -> answered).
class AnswerFlow extends Notifier<AsyncValue<HotelierQuestion>?> {
  AnswerFlow(this.question);

  final HotelierQuestion question;
  static const _maxPolls = 60;

  @override
  AsyncValue<HotelierQuestion>? build() => null;

  Future<void> submit(String text) async {
    final api = ref.read(apiProvider).getHotelierApi();
    state = const AsyncLoading();
    try {
      var q = (await api.answerQuestion(
        questionId: question.id,
        hotelierAnswer: HotelierAnswer((b) => b.text = text),
      )).data!;
      state = AsyncData(q);
      for (var i = 0; q.status == HotelierQuestionStatusEnum.parsing && i < _maxPolls; i++) {
        await Future<void>.delayed(ref.read(pollIntervalProvider));
        final interval = ref.read(pollIntervalProvider);
        q = (await withRetry(() => api.getQuestion(questionId: question.id), interval)).data!;
        state = AsyncData(q);
      }
      ref
        ..invalidate(questionsProvider(question.hotelId))
        ..invalidate(factsProvider(question.hotelId));
    } on Object catch (e, st) {
      state = AsyncError(e, st);
    }
  }
}

final answerFlowProvider =
    NotifierProvider.family<AnswerFlow, AsyncValue<HotelierQuestion>?, HotelierQuestion>(
      AnswerFlow.new,
    );
