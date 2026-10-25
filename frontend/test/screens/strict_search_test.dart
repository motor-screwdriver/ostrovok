import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/widgets/hotel_map.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

Map<String, dynamic> strictResponse({bool promoted = false}) {
  final body = Map<String, dynamic>.from(Reply.fixture('search_response.json').body! as Map);
  final original = (body['results'] as List).first as Map;
  final unknown = Map<String, dynamic>.from(original)
    ..['hotel'] = {
      ...original['hotel'] as Map,
      'id': 'unknown-hotel',
      'name': 'Synthetic unknown hotel',
    };
  unknown['matches'] = [
    for (final match in original['matches'] as List)
      {
        ...match as Map,
        'status': promoted ? 'match' : 'unknown',
        'details': {
          'research_active': !promoted,
          'research_status': promoted ? 'confirmed' : 'queued',
        },
      },
  ];
  body['results'] = [original, if (promoted) unknown];
  body['needs_verification'] = promoted ? <Object>[] : [unknown];
  return body;
}

void main() {
  testWidgets('counter and map include confirmed hotels only; refresh promotes candidate', (
    tester,
  ) async {
    final api = await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': Reply(strictResponse()),
        'GET /api/v1/search/:id': Reply(strictResponse(promoted: true)),
      },
    );
    await tester.enterText(find.byType(TextField), 'С завтраком и парковкой');
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();
    expect(find.text('Нашли 1 отель'), findsOneWidget);
    expect(find.text('Требуют проверки: 1'), findsOneWidget);
    final map = tester.widget<HotelMap>(find.byType(HotelMap));
    expect(map.hotels.length, 1);
    expect(map.hotels.any((h) => h.id == 'unknown-hotel'), isFalse);
    expect((api.calls.firstWhere((c) => c.path == '/api/v1/search').data as Map)['limit'], 15);
    await tester.pump(const Duration(seconds: 5));
    await tester.pumpAndSettle();
    expect(find.text('Нашли 2 отеля'), findsOneWidget);
    expect(find.textContaining('Требуют проверки:'), findsNothing);
    expect(tester.widget<HotelMap>(find.byType(HotelMap)).hotels.length, 2);
    await disposeApp(tester);
  });
}
