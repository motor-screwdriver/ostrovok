// Экран ленты (рилсов): открытие по ссылке, слайдшоу, лайк/агент/шеринг,
// переключение «Список/Лента» в обе стороны. Ловит: пропавшую карточку отеля,
// сломанный счётчик слайдов, потерю запроса при смене вида.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/reels/reel_details.dart';
import 'package:odin_app/features/reels/reel_media.dart';

import '../support/pump_app.dart';

void main() {
  _feed();
  _actions();
  _details();
  _switch();
}

void _feed() {
  testWidgets('test_reels_open_by_link_show_hotel_card_and_slide_counter', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер');

    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    // счётчик слайдшоу первого рилса в медиа (ScoreBox карточки тоже показывает «N/M»;
    // соседние страницы ленты предзагружены — счётчик может быть не один)
    expect(find.descendant(of: find.byType(ReelMedia), matching: find.text('1/3')), findsWidgets);
    expect(find.text('Сравнить'), findsWidgets);
  });

  testWidgets('test_reel_photos_advance_only_in_details_sheet', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер');

    await tester.pump(const Duration(seconds: 5)); // лента сама не листает
    expect(find.descendant(of: find.byType(ReelMedia), matching: find.text('1/3')), findsWidgets);

    await tester.tap(find.textContaining('Hotel Miramar Barcelona').first);
    await tester.pumpAndSettle();
    await tester.pump(const Duration(seconds: 4, milliseconds: 10));
    await tester.pump(const Duration(milliseconds: 400));

    // карусель в шторке листается сама (ScoreBox рилса тоже показывает «2/3» — ищем в шторке)
    expect(
      find.descendant(of: find.byType(ReelDetails), matching: find.text('2/3')),
      findsOneWidget,
    );
    await disposeApp(tester);
  });
}

/// Действия рилса: лайк, окно агента, шеринг, справка по названию.
void _actions() {
  testWidgets('test_reel_double_tap_likes_and_actions_open_windows', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер');

    // двойной тап по медиа — лайк: сердце панели заливается (панель только у активного рилса;
    // тапаем в фиксированную точку экрана — соседние страницы предзагружены и вне экрана)
    await tester.tapAt(const Offset(400, 200));
    await tester.pump(const Duration(milliseconds: 150));
    await tester.tapAt(const Offset(400, 200));
    await tester.pumpAndSettle();
    expect(find.byTooltip('Нравится'), findsOneWidget);
    expect(find.byIcon(Icons.favorite_rounded), findsWidgets); // вспыхнувшее + залитое

    await tester.tap(find.byTooltip('Комментарий')); // окно агента по отелю
    await tester.pumpAndSettle();
    expect(find.text('Агент по отелю'), findsOneWidget);
    await tester.tapAt(const Offset(10, 10)); // закрываем шторку тапом по барьеру
    await tester.pumpAndSettle();

    await tester.tap(find.byTooltip('Поделиться'));
    await tester.pumpAndSettle();
    expect(find.text('Скопировать ссылку'), findsOneWidget);
    await tester.tap(find.text('Скопировать ссылку'));
    await tester.pumpAndSettle();
    expect(find.text('Ссылка скопирована'), findsOneWidget);
    await disposeApp(tester);
  });
}

/// Справка по названию и пустая лента.
void _details() {
  testWidgets('test_reel_tap_hotel_name_opens_details_sheet', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер'); // 800x600 — узко, значит шторка

    await tester.tap(find.textContaining('Hotel Miramar Barcelona').first);
    await tester.pumpAndSettle();

    expect(find.text('По вашему запросу'), findsOneWidget);
    expect(find.text('Почему этот отель'), findsOneWidget);
    expect(find.text('Всё об отеле'), findsOneWidget);
    await disposeApp(tester);
  });

  testWidgets('test_reels_without_query_invites_to_search', (tester) async {
    await pumpApp(tester, location: '/reels');

    expect(find.text('Что важно в отеле?'), findsOneWidget);
  });
}

void _switch() {
  testWidgets('test_reels_keyboard_arrows_flip_hotels', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер');

    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    await tester.sendKeyDownEvent(LogicalKeyboardKey.arrowDown);
    await tester.pumpAndSettle();

    expect(find.textContaining('W Barcelona'), findsWidgets);
    await disposeApp(tester);
  });

  testWidgets('test_reels_switch_to_list_keeps_the_query', (tester) async {
    await pumpApp(tester, location: '/reels?q=тихий номер');

    await tester.tap(find.text('Список'));
    await tester.pumpAndSettle();

    expect(find.text('Нашли 4 отеля'), findsOneWidget);
  });

  testWidgets('test_search_switch_to_reels_opens_the_feed', (tester) async {
    await pumpApp(tester);
    await tester.enterText(find.byType(TextField), 'тихий номер');
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();

    await tester.tap(find.text('Лента'));
    await tester.pumpAndSettle();

    expect(find.textContaining('Hotel Miramar Barcelona'), findsWidgets);
    expect(find.descendant(of: find.byType(ReelMedia), matching: find.text('1/3')), findsWidgets);
    expect(find.byTooltip('К результатам поиска'), findsOneWidget);
  });
}
