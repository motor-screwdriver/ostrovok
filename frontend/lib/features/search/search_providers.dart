import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/search/search_refresh.dart';
import 'package:odin_app/features/search/trip_dates.dart';

/// Примеры запросов для чипов (раздел 9.1 ТЗ).
const exampleQueries = [
  'тихий номер с видом на закат недалеко от моря',
  'с собакой до 10 кг, рядом парк',
  'чтобы ночью работала аптека и был быстрый интернет',
  'с видом на Саграду Фамилию',
  'с видом на море, чтобы дойти до пляжа за 10 минут',
];

/// Отправленный запрос; null — поиск ещё не запускали.
class QueryNotifier extends Notifier<String?> {
  @override
  String? build() => null;

  void submit(String text) => state = text.trim().isEmpty ? null : text.trim();
}

/// На главную: поле пустое, выдача сброшена — снова приветствие с примерами.
void resetSearch(WidgetRef ref) {
  ref.read(queryDisplayProvider.notifier).text = '';
  ref.read(queryProvider.notifier).submit('');
}

final NotifierProvider<QueryNotifier, String?> queryProvider =
    NotifierProvider<QueryNotifier, String?>(QueryNotifier.new);

/// Текст, показанный в поле. Сервер может безопасно поправить опечатки, не повторяя поиск.
class QueryDisplayNotifier extends Notifier<String?> {
  @override
  String? build() => null;

  String? get text => state;
  set text(String text) => state = text;
}

final NotifierProvider<QueryDisplayNotifier, String?> queryDisplayProvider =
    NotifierProvider<QueryDisplayNotifier, String?>(QueryDisplayNotifier.new);

final searchProvider = StreamProvider.autoDispose<SearchResponse?>((ref) async* {
  final query = ref.watch(queryProvider);
  if (query == null) {
    yield null;
    return;
  }
  final trip = ref.watch(tripDatesProvider);
  final r = await ref
      .watch(apiProvider)
      .getSearchApi()
      .search(
        searchRequest: SearchRequest((b) {
          b
            ..query = query
            ..limit = 15;
          applyTrip(b, trip);
        }),
      );
  // Карточки первых отелей подтягиваются фоном: тап по результату открывает отель без ожидания сети.
  for (final x in r.data?.results.take(_prefetch) ?? const <SearchResult>[]) {
    ref.read(hotelProvider(x.hotel.id).future).ignore();
  }
  if (!ref.mounted) return;
  if (r.data != null) {
    ref.read(queryDisplayProvider.notifier).text = r.data!.query;
    yield* followSearch(ref, ref.read(dioProvider), r.data!, const Duration(seconds: 5));
  }
});

const _prefetch = 3;

/// Отели, выбранные для сравнения (2–3).
class CompareSelection extends Notifier<List<String>> {
  static const max = 3;

  @override
  List<String> build() => const [];

  /// false, если отель не добавлен из-за лимита.
  bool toggle(String id) {
    if (state.contains(id)) {
      state = [...state]..remove(id);
      return true;
    }
    if (state.length >= max) return false;
    state = [...state, id];
    return true;
  }

  void clear() => state = const [];
}

final NotifierProvider<CompareSelection, List<String>> compareSelectionProvider =
    NotifierProvider<CompareSelection, List<String>>(CompareSelection.new);

/// Отель, подсвеченный на карте/в списке.
class FocusedHotel extends Notifier<String?> {
  @override
  String? build() => null;

  // Отдельный метод, а не сеттер: Notifier.state нельзя присвоить снаружи.
  // ignore: use_setters_to_change_properties
  void focus(String? id) => state = id;
}

final NotifierProvider<FocusedHotel, String?> focusedHotelProvider =
    NotifierProvider<FocusedHotel, String?>(FocusedHotel.new);

/// Прогресс расчёта нового признака, пока не станет ready/rejected.
final featureProgressProvider = StreamProvider.autoDispose.family<FeatureProgress, String>((
  ref,
  requestId,
) {
  final api = ref.watch(apiProvider).getCatalogApi();
  return poll(
    () async => (await api.getFeatureRequest(requestId: requestId)).data!,
    (p) =>
        p.status == FeatureProgressStatusEnum.ready ||
        p.status == FeatureProgressStatusEnum.rejected ||
        p.status == FeatureProgressStatusEnum.failed,
    ref.watch(pollIntervalProvider),
  );
});

/// Отель, к карточке которого нужно прокрутить список (нажатие на метку карты).
class ScrollTarget extends Notifier<String?> {
  @override
  String? build() => null;

  // Notifier.state нельзя присвоить снаружи.
  // ignore: use_setters_to_change_properties
  void jump(String? id) => state = id;
}

final NotifierProvider<ScrollTarget, String?> scrollTargetProvider =
    NotifierProvider<ScrollTarget, String?>(ScrollTarget.new);
