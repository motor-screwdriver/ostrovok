// Медиа рилса: пустой рилс — штриховка без счётчика; тап по половинам листает слайды.
import 'package:built_collection/built_collection.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/reels/reel_media.dart';
import 'package:odin_app/widgets/hotel_photo.dart';

Media _photo(String name) => Media(
  (b) => b
    ..url = 'https://img/$name.jpg'
    ..source_ = 'wikimedia_commons',
);

void main() {
  testWidgets('test_reel_media_empty_shows_hatch_without_counter', (tester) async {
    await tester.pumpWidget(
      MaterialApp(home: ReelMedia(videoUrl: null, photos: BuiltList<Media>(), active: true)),
    );

    expect(find.text('0/0'), findsNothing);
    // штриховка «данных нет» (второй CustomPaint в дереве — внутренний у Tooltip)
    expect(
      find.byWidgetPredicate((w) => w is CustomPaint && w.painter is HatchPainter),
      findsOneWidget,
    );
  });

  testWidgets('test_reel_media_tap_zones_flip_slides', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: ReelMedia(
          videoUrl: null,
          photos: BuiltList<Media>([_photo('a'), _photo('b')]),
          active: true,
        ),
      ),
    );

    expect(find.text('1/2'), findsOneWidget);
    await tester.tap(find.byType(GestureDetector).last); // правая половина — следующий слайд
    await tester.pump(const Duration(milliseconds: 300));

    expect(find.text('2/2'), findsOneWidget);
  });
}
