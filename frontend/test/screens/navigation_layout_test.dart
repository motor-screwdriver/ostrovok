import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/reels/reels_stage.dart';

import '../support/pump_app.dart';

void main() {
  testWidgets('brand returns from new condition to search', (tester) async {
    await pumpApp(tester, location: '/features/new');
    await tester.tap(find.byTooltip('На главную'));
    await tester.pumpAndSettle();
    expect(find.text('Найти'), findsOneWidget);
    await disposeApp(tester);
  });

  testWidgets('desktop shorts remain portrait with a separate details panel', (tester) async {
    tester.view.physicalSize = const Size(1280, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    var next = 0;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ReelsStage(
            toolbar: const Text('Лента'),
            onPrevious: () {},
            onNext: () => next++,
            details: const SizedBox.expand(key: Key('details')),
            child: const ColoredBox(key: Key('frame'), color: Colors.black),
          ),
        ),
      ),
    );
    final frame = tester.getRect(find.byKey(const Key('frame')));
    final details = tester.getRect(find.byKey(const Key('details')));
    expect(frame.width / frame.height, closeTo(9 / 16, 0.001));
    expect(frame.right, lessThan(details.left));
    await tester.tap(find.byTooltip('Следующий отель'));
    expect(next, 1);
    expect(tester.takeException(), isNull);
  });
}
