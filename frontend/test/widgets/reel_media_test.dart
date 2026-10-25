// Медиа рилса: пустой рилс — штриховка без счётчика; тап по половинам листает слайды
// (с паузой 300 мс — отличаем от двойного тапа-лайка), двойной тап лайкает с сердцем.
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
  _slides();
  _likes();
}

void _slides() {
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
    // свайп влево — второй слайд (сразу, без предшествующего тапа: animateToPage держит анимацию)
    await tester.fling(find.byType(ReelMedia), const Offset(-100, 0), 500);
    await tester.pumpAndSettle();
    expect(find.text('2/2'), findsOneWidget);

    final media = tester.getTopRight(find.byType(ReelMedia)); // тап по правой половине — назад
    await tester.tapAt(Offset(media.dx - 60, 300));
    await tester.pump(const Duration(milliseconds: 350)); // одиночный тап ждёт возможный двойной
    await tester.pumpAndSettle();
    expect(find.text('1/2'), findsOneWidget);
  });
}

void _likes() {
  testWidgets('test_reel_media_double_tap_likes_with_heart', (tester) async {
    var likes = 0;
    await tester.pumpWidget(
      MaterialApp(
        home: ReelMedia(
          videoUrl: null,
          photos: BuiltList<Media>([_photo('a'), _photo('b')]),
          active: true,
          onDoubleTapLike: () => likes++,
        ),
      ),
    );

    final media = tester.getTopRight(find.byType(ReelMedia));
    await tester.tapAt(Offset(media.dx - 60, 300));
    await tester.pump(const Duration(milliseconds: 150)); // второй тап — до истечения паузы
    await tester.tapAt(Offset(media.dx - 60, 300));
    await tester.pumpAndSettle();

    expect(likes, 1);
    expect(find.byIcon(Icons.favorite_rounded), findsOneWidget); // вспыхнувшее сердце
    expect(find.text('1/2'), findsOneWidget); // слайд не перелистнулся
  });
}
