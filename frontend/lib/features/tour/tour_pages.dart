import 'package:odin_app/features/tour/tour_steps.dart';

/// Гайды всех страниц по id; id страницы — [tourFor].
const tours = <String, Tour>{
  'search': searchTour,
  'hotel': _hotel,
  'compare': _compare,
  'reels': _reels,
  'hotelier': _hotelier,
  'cabinet': _cabinet,
  'feature': _feature,
};

/// Какой гайд у страницы по адресу (`/hotelier?hotel=…` — кабинет, без отеля — выбор отеля).
String? tourFor(String location) {
  final uri = Uri.parse(location);
  return switch (uri.path) {
    '/' || '' => 'search',
    '/compare' => 'compare',
    '/reels' => 'reels',
    '/features/new' => 'feature',
    '/hotelier' => uri.queryParameters.containsKey('hotel') ? 'cabinet' : 'hotelier',
    final p when p.startsWith('/hotel/') => 'hotel',
    _ => null,
  };
}

const _hotel = Tour(
  offer: 'Это карточка отеля. Покажу, как читать проверки и где доказательства: 30 секунд.',
  steps: [
    TourStep(
      target: 'hotel_main',
      text: 'Главное об отеле одной строкой: вид, закат, минуты до пляжа и метро, воздух.',
    ),
    TourStep(
      target: 'hotel_attention',
      text: 'Минусы не прячем: стройка, подъём, толпы туристов видны до достоинств.',
    ),
    TourStep(
      target: 'hotel_groups',
      text:
          'Каждая строка раскрывается: откуда значение и насколько уверены. '
          'Полоски справа: чем больше синих, тем надёжнее данные.',
    ),
    TourStep(
      target: 'hotel_compass',
      text: 'Компас фасадов: какие стороны смотрят на море, закат или тихий двор.',
    ),
    TourStep(
      target: 'hotel_room',
      text:
          'Нужен конкретный номер? Агент напишет отелю просьбу на его языке: '
          'этаж, сторона, тишина.',
    ),
    TourStep(
      target: 'hotel_sources',
      text: 'Все источники, из которых собрана карточка. Ничего на слово.',
      button: 'Понятно',
      action: TourAction.finish,
    ),
  ],
);

const _compare = Tour(
  offer: 'Это сравнение отелей. Покажу, как быстро понять, какой лучше: 20 секунд.',
  steps: [
    TourStep(
      target: 'compare_heads',
      text: 'Отели рядом. Под каждым итог: в скольких условиях он лучше остальных.',
    ),
    TourStep(
      target: 'compare_toggle',
      text: 'Одинаковое скрыто, видно только различия. «Все» покажет полную таблицу.',
    ),
    TourStep(
      target: 'compare_rows',
      text: 'Зелёным лучший ответ в строке, с пояснением: какой фасад, с какого этажа.',
      button: 'Понятно',
      action: TourAction.finish,
    ),
  ],
);

const _reels = Tour(
  offer: 'Это лента: выдача как шортсы. Покажу, что здесь можно делать: 15 секунд.',
  steps: [
    TourStep(
      target: 'reel_caption',
      text:
          'Отель из вашей выдачи и что в нём совпало с запросом. '
          'Нажмите на название, чтобы увидеть все проверки.',
    ),
    TourStep(
      target: 'reel_actions',
      text:
          '«Спросить»: агент ответит про этот отель по данным. '
          '«Сравнить» добавит его в сравнение, «Поделиться» даст ссылку.',
    ),
    TourStep(
      target: 'reel_caption',
      text: 'Следующий отель: свайп вверх или стрелка ↓ на клавиатуре.',
      button: 'Смотреть',
      action: TourAction.finish,
    ),
  ],
);

const _hotelier = Tour(
  offer: 'Вы отельер? Покажу, как гости начнут находить ваш отель по новым запросам.',
  steps: [
    TourStep(
      target: 'hotelier_search',
      text: 'Найдите свой отель по названию. Это демо, вход не нужен.',
    ),
    TourStep(
      target: 'hotelier_list',
      text:
          'Число справа: сколько вопросов гостей мы не смогли проверить по открытым данным. '
          'Откройте отель, чтобы ответить.',
      button: 'Понятно',
      action: TourAction.finish,
    ),
  ],
);

const _cabinet = Tour(
  offer: 'Это кабинет отеля. Покажу, как за минуту добавить отелю новых гостей.',
  steps: [
    TourStep(
      target: 'cabinet_impact',
      text: 'Сколько вопросов гостей без ответа. Каждый ответ даёт отелю новые запросы в поиске.',
    ),
    TourStep(
      target: 'cabinet_question',
      text: 'Ответьте «да» или «нет» или напишите своими словами: агент разберёт ответ сам.',
    ),
    TourStep(
      target: 'cabinet_tabs',
      text:
          'Расхождения: где ваши данные спорят с открытыми. Паспорт: что гости искали и не нашли. '
          'Номера: какой номер на какую сторону.',
    ),
    TourStep(
      target: 'cabinet_preview',
      text: 'А так отель видят гости: та же карточка, что в поиске.',
      button: 'Понятно',
      action: TourAction.finish,
    ),
  ],
);

const _feature = Tour(
  offer: 'Не нашли нужного условия? Покажу, как агент добавит его в поиск сам.',
  steps: [
    TourStep(
      target: 'feature_input',
      text: 'Опишите условие словами, например «рядом зарядка для электромобиля».',
    ),
    TourStep(
      target: 'feature_create',
      text:
          'Агент найдёт открытые данные, напишет проверку и прогонит её по всем отелям. '
          'Ход расчёта будет виден здесь же.',
    ),
    TourStep(
      target: 'feature_catalog',
      text: 'А это условия, что уже есть. Полоска: у какой доли отелей ответ уже известен.',
      button: 'Понятно',
      action: TourAction.finish,
    ),
  ],
);
