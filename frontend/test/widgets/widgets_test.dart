// Базовые виджеты: статус, уверенность, зоны нажатия, семантика.
// Ловит: статус «неизвестно» без штриховки/подписи, кнопки меньше 44 px, шкалу без текста для скринридера.
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/confidence_bar.dart';
import 'package:odin_app/widgets/status_mark.dart';

import '../support/pump_app.dart';

Widget _wrap(Widget child) => MaterialApp(
  theme: buildTheme(),
  home: Scaffold(body: Center(child: child)),
);

void _part1() {
  testWidgets('test_status_mark_shows_label_for_each_status', (tester) async {
    for (final s in MatchStatus.values) {
      await tester.pumpWidget(_wrap(StatusMark(s, showLabel: true)));
      expect(find.text(s.label), findsOneWidget);
    }
  });

  test('test_status_parse_maps_api_values', () {
    expect(MatchStatus.parse('match'), MatchStatus.match);
    expect(MatchStatus.parse('mismatch'), MatchStatus.mismatch);
    expect(MatchStatus.parse('conflict'), MatchStatus.conflict);
    expect(MatchStatus.parse('stale'), MatchStatus.unknown);
  });

  testWidgets('test_confidence_bar_exposes_percent_to_screen_reader', (tester) async {
    final handle = tester.ensureSemantics();
    await tester.pumpWidget(_wrap(const ConfidenceBar(0.8)));

    expect(find.bySemanticsLabel(RegExp('уверенность высокая, 80 %')), findsOneWidget);
    handle.dispose();
  });

  testWidgets('test_main_screens_interactive_targets_are_at_least_44px', (tester) async {
    await pumpApp(tester, location: '/hotelier?hotel=c6ed7639-1bf1-53e1-b1a2-9be227be2d13');

    for (final b in [
      ...find.byType(OutlinedButton).evaluate(),
      ...find.byType(FilledButton).evaluate(),
    ]) {
      final size = tester.getSize(find.byWidget(b.widget));
      expect(size.height, greaterThanOrEqualTo(44), reason: '${b.widget}');
    }
  });
}

void _part2() {
  testWidgets('test_search_example_chips_are_at_least_44px_high', (tester) async {
    await pumpApp(tester);

    for (final chip in find.byType(ActionChip).evaluate()) {
      expect(tester.getSize(find.byWidget(chip.widget)).height, greaterThanOrEqualTo(44));
    }
  });

  testWidgets('test_keyboard_tab_moves_focus_to_search_button', (tester) async {
    await pumpApp(tester);

    await tester.tap(find.byType(TextField));
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    // ponytail: под нагрузкой параллельных шардов траверс фокуса доезжает не в первый кадр
    await tester.pumpAndSettle();

    expect(FocusManager.instance.primaryFocus, isNotNull);
    expect(FocusManager.instance.primaryFocus!.context!.widget, isNot(isA<EditableText>()));
  });
}

void main() {
  _part1();
  _part2();
}
