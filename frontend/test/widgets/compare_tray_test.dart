// Панель сравнения с autoHide: исчезает через 2 с, выбор жив, новое добавление возвращает панель.
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/search/compare_tray.dart';
import 'package:odin_app/features/search/search_providers.dart';

void main() {
  testWidgets('test_compare_tray_autohide_returns_on_new_pick', (tester) async {
    final container = ProviderContainer();
    addTearDown(container.dispose);
    await tester.pumpWidget(
      UncontrolledProviderScope(
        container: container,
        child: const MaterialApp(
          home: Scaffold(
            body: Align(
              alignment: Alignment.bottomCenter,
              child: CompareTray(autoHide: Duration(seconds: 2)),
            ),
          ),
        ),
      ),
    );

    container.read(compareSelectionProvider.notifier).toggle('a');
    await tester.pump();
    expect(find.textContaining('Отель отмечен'), findsOneWidget);

    await tester.pump(const Duration(seconds: 2, milliseconds: 50)); // сама ушла
    expect(find.textContaining('Отель отмечен'), findsNothing);

    container
        .read(compareSelectionProvider.notifier)
        .toggle('b'); // выбор сохранился, панель вернулась
    await tester.pump();
    expect(find.textContaining('Отмечено 2 из'), findsOneWidget);
  });
}
