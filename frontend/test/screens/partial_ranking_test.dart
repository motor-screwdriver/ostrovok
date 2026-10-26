import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/widgets/hotel_map.dart';

import '../support/fake_api.dart';
import '../support/pump_app.dart';

const codes = ['breakfast', 'parking', 'pool', 'quiet_room'];

Map<String, dynamic> partialResponse({bool refresh = false}) {
  final body = Map<String, dynamic>.from(Reply.fixture('search_response.json').body! as Map);
  final base = (body['results'] as List).first as Map;
  Map<String, Object?> row(int id, int count) => _row(base, id, count, refresh);
  body['parsed'] = {
    'must': [
      for (final code in codes) {'feature_code': code, 'op': 'eq', 'value': true},
    ],
    'nice': <Object>[],
    'unmapped': <String>[],
  };
  body['results'] = [row(4, 4), row(3, 3), if (refresh) row(6, 2), row(2, 2), row(1, 1)];
  body['needs_verification'] = [if (!refresh) row(6, 0), row(7, 0)];
  return body;
}

Map<String, Object?> _row(Map<dynamic, dynamic> base, int id, int count, bool refresh) => {
  ...base.cast<String, Object?>(),
  'hotel': {
    ...(base['hotel'] as Map).cast<String, Object?>(),
    'id': 'h$id',
    'name': 'Synthetic $id',
  },
  'matched_count': count,
  'total_conditions': 4,
  'independently_verified_count': count,
  'matches': [
    for (final (i, code) in codes.indexed)
      {
        'feature_code': code,
        'title': code,
        'required': true,
        'status': i < count ? 'match' : 'unknown',
        'confidence': i < count ? .8 : 0,
        'value': i < count ? true : null,
        'observation_ids': i < count ? ['obs-$id-$i'] : <String>[],
        'details': {
          'verification_status': i < count ? 'independently_verified' : 'unknown',
          'research_status': i < count ? 'confirmed' : 'queued',
          'research_active': !refresh && i >= count,
        },
      },
  ],
};

void main() {
  testWidgets('partial counts, independent numbering and map order survive refresh', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(1600, 2200));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    await pumpApp(
      tester,
      routes: {
        'POST /api/v1/search': Reply(partialResponse()),
        'GET /api/v1/search/:id': Reply(partialResponse(refresh: true)),
      },
    );
    await tester.enterText(
      find.byType(TextField),
      'Отель с завтраком, парковкой, бассейном и тихим номером',
    );
    await tester.tap(find.text('Найти'));
    await tester.pumpAndSettle();
    expect(find.text('Совпадает 3 из 4 условий'), findsOneWidget);
    expect(find.text('1. Synthetic 4'), findsOneWidget);
    expect(find.text('1. Synthetic 6'), findsOneWidget);
    expect(find.text('2. Synthetic 7'), findsOneWidget);
    expect(find.textContaining('0. Synthetic'), findsNothing);
    expect(_mapIds(tester).join(','), 'h4,h3,h2,h1');
    await tester.pump(const Duration(seconds: 5));
    await tester.pumpAndSettle();
    expect(find.text('3. Synthetic 6'), findsOneWidget);
    expect(find.text('1. Synthetic 7'), findsOneWidget);
    expect(_mapIds(tester).join(','), 'h4,h3,h6,h2,h1');
    await disposeApp(tester);
  });
}

Iterable<String> _mapIds(WidgetTester tester) =>
    tester.widget<HotelMap>(find.byType(HotelMap)).hotels.map((h) => h.id);
