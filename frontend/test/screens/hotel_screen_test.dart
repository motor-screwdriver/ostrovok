// Экран отеля: группы признаков, раскрытие доказательства, компас сторон, конфликты.
// Ловит: потерю цитаты/источника в доказательстве, пустой компас, неявные конфликты,
// шум «нет · видно 0 %» вместо одной сводки.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/compass_model.dart';
import 'package:odin_app/features/hotel/facade_compass.dart';
import 'package:odin_app/widgets/states.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const _id = 'c6ed7639-1bf1-53e1-b1a2-9be227be2d13';

void _part1() {
  testWidgets('test_hotel_screen_shows_groups_summary_and_compass_with_side_info', (tester) async {
    final handle = tester.ensureSemantics();
    await pumpApp(tester, location: '/hotel/$_id');

    expect(find.text('Вид и свет'), findsOneWidget);
    expect(find.text('Шум и спокойствие'), findsOneWidget);
    expect(find.text('Главное'), findsOneWidget);
    expect(find.text('Стороны здания'), findsOneWidget);
    expect(find.byType(FacadeCompass), findsOneWidget);
    // Один ряд на признак, а не по строке на фасад: сводка «на 1 из 2 сторон».
    expect(find.text('1 из 2 сторон'), findsWidgets);
    await tester.ensureVisible(find.byKey(const ValueKey('compass-dial')));
    await tester.pumpAndSettle();
    // Каждая сторона доступна скринридеру со значениями всех слоёв.
    expect(find.semantics.byLabel(RegExp('юго-восток.*Море: есть, с 3-го этажа')), findsOneWidget);
    expect(find.semantics.byLabel(RegExp('запад.*Тишина: шумно, 58 дБ')), findsOneWidget);
    handle.dispose();
  });
}

void _compass() {
  testWidgets('test_hotel_screen_compass_layer_and_tap_select_side', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    // По умолчанию слой «Море»: выбрана лучшая сторона — юго-восток.
    expect(find.text('Юго-восток'), findsOneWidget);
    final sunsetLayer = find.descendant(
      of: find.byType(SegmentedButton<CompassLayer>),
      matching: find.text('Закат'),
    );
    await tester.ensureVisible(sunsetLayer); // паспорт отеля сдвинул компас за первый экран
    await tester.pumpAndSettle();
    await tester.tap(sunsetLayer);
    await tester.pumpAndSettle();
    expect(find.text('Запад'), findsOneWidget);
    // Тап по сектору юго-востока (справа внизу от центра круга).
    await tester.ensureVisible(find.byKey(const ValueKey('compass-dial')));
    await tester.pumpAndSettle();
    final center = tester.getCenter(find.byKey(const ValueKey('compass-dial')));
    await tester.tapAt(center + const Offset(50, 50));
    await tester.pumpAndSettle();
    expect(find.text('Юго-восток'), findsOneWidget);
  });
}

void _evidence() {
  testWidgets('test_hotel_screen_tap_value_reveals_evidence_with_source_method_date', (
    tester,
  ) async {
    await pumpApp(tester, location: '/hotel/$_id');

    expect(find.textContaining('Модель высот зданий'), findsNothing);
    await tester.ensureVisible(find.text('Вид на море'));
    await tester.tap(find.text('Вид на море'));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('юго-восточный фасад').first);
    await tester.tap(find.text('юго-восточный фасад').first);
    await tester.pumpAndSettle();

    expect(find.textContaining('Модель высот зданий'), findsOneWidget);
    expect(find.byTooltip('расчёт по карте'), findsOneWidget);
    expect(find.textContaining('20.10.2026'), findsOneWidget);
    // Параметры спрятаны, пока не нажали «Параметры расчёта».
    expect(find.text('sector_deg'), findsNothing);
    await tester.tap(find.text('Параметры расчёта'));
    await tester.pumpAndSettle();
    expect(find.text('sector_deg'), findsOneWidget);
  });

  testWidgets('test_hotel_screen_quote_is_shown_in_evidence', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    await tester.ensureVisible(find.text('Можно с питомцами'));
    await tester.tap(find.text('Можно с питомцами'));
    await tester.pumpAndSettle();
    expect(find.textContaining('принимаем собак до 10 кг'), findsOneWidget);
  });
}

void _part1b() {
  testWidgets('test_hotel_screen_evidence_has_source_link', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    await tester.ensureVisible(find.text('Качество воздуха'));
    await tester.tap(find.text('Качество воздуха'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Сеть мониторинга воздуха XVPCA'), findsOneWidget);
    expect(find.byTooltip('Открыть источник'), findsOneWidget);
  });
}

void _part2() {
  testWidgets('test_hotel_screen_conflict_is_shown_explicitly_with_both_sources', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/$_id',
      routes: {'GET /api/v1/hotels/:id': Reply.fixture('hotel_detail_conflict.json')},
    );

    expect(find.text('расходятся'), findsWidgets);
    // Строка конфликта раскрыта сама: оба источника на виду.
    expect(find.textContaining('Реестр туризма Каталонии 4★'), findsOneWidget);
    expect(find.textContaining('OpenStreetMap 3★'), findsOneWidget);
  });

  testWidgets('test_hotel_screen_not_found_shows_plain_error', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/$_id',
      routes: {'GET /api/v1/hotels/:id': Reply.error(404, 'not_found', 'нет')},
    );

    expect(find.byType(ErrorView), findsOneWidget);
    expect(find.text('Не нашли такую запись. Возможно, её уже удалили.'), findsOneWidget);
  });
}

void _part3() {
  testWidgets('test_hotel_screen_without_features_shows_empty_state', (tester) async {
    await pumpApp(
      tester,
      location: '/hotel/$_id',
      routes: {
        'GET /api/v1/hotels/:id': const Reply({
          'hotel': {'id': _id, 'name': 'Hotel X', 'lat': 41.38, 'lon': 2.17},
          'units': <Object>[],
          'features': <Object>[],
          'media': <Object>[],
          'sources': <Object>[],
        }),
      },
    );

    expect(find.text('Данных пока нет'), findsOneWidget);
    expect(find.text('Данные ещё собираются'), findsOneWidget);
    expect(find.text('Стороны здания'), findsNothing);
  });
}

/// Карта доказательств: слои из тех же наблюдений, легенда-переключатель.
void _evidenceMap() {
  testWidgets('test_hotel_screen_shows_evidence_map_with_legend', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    expect(find.text('Откуда данные'), findsOneWidget);
    expect(find.text('секторы обзора · 1'), findsOneWidget); // вид на море, клин ±60°
    expect(find.text('шум фасадов, дБ · 2'), findsOneWidget); // 47 и 58 дБ
    expect(find.text('Пешком до пляжа · 6 точек'), findsOneWidget); // маршрут из доказательства
    expect(find.text('солнце по месяцам · 2'), findsOneWidget); // закат: июнь и декабрь

    // тап по чипу легенды прячет слой
    final chip = find.text('солнце по месяцам · 2');
    await tester.ensureVisible(chip);
    await tester.pumpAndSettle();
    await tester.tap(chip);
    await tester.pumpAndSettle();
    expect(find.text('солнце по месяцам — скрыто'), findsOneWidget);
  });
}

void main() {
  _part1();
  _attention();
  _passport();
  _scenarios();
  _evidenceMap();
  _compass();
  _evidence();
  _part1b();
  _part2();
  _part3();
}

/// Панель «Сценарии»: составные признаки каталога, посчитанные по значениям отеля.
void _scenarios() {
  testWidgets('test_hotel_screen_counts_scenario_fit_from_own_values', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    // quiet_side есть, детские площадки и больницы в фикстуре нет: 1 из 3, пробел виден.
    expect(find.text('Сценарии'), findsOneWidget);
    expect(find.text('Спокойно с детьми · 1 из 3'), findsOneWidget);
  });
}

/// Публичный «Паспорт отеля»: полнота и свежесть данных видны до чтения признаков.
void _passport() {
  testWidgets('test_hotel_screen_shows_public_passport_with_known_share', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    // 8 известных признаков из 9 в каталоге (фикстуры) и дата последнего обновления.
    expect(find.text('Паспорт отеля'), findsOneWidget);
    expect(find.text('8 / 9'), findsOneWidget);
    expect(find.textContaining('признаков известно · обновлено'), findsOneWidget);
    expect(find.textContaining('требуют проверки'), findsNothing); // всё свежее — строки нет

    // Пробел виден и разворачивается: неизвестные признаки каталога — поимённо.
    expect(find.text('Нет данных: 2'), findsOneWidget); // сценарий и зарядка для электромобиля
    await tester.ensureVisible(find.text('Нет данных: 2'));
    await tester.tap(find.text('Нет данных: 2'));
    await tester.pumpAndSettle();
    expect(find.text('Спокойно с детьми'), findsAtLeastNWidgets(1));
    expect(find.text('Зарядка для электромобиля рядом'), findsOneWidget);
  });
}

void _attention() {
  testWidgets('test_hotel_screen_shows_attention_panel_before_groups', (tester) async {
    await pumpApp(tester, location: '/hotel/$_id');

    // «Что стоит знать»: предупреждение с флагом attention из каталога, с известным значением.
    expect(find.text('Что стоит знать'), findsOneWidget);
    expect(find.text('Стройка рядом'), findsOneWidget);
    // Неизвестные attention-признаки не занимают раздел.
    expect(find.text('Туристическая нагрузка квартала'), findsNothing);
  });
}
