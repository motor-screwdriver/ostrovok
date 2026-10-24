// Контракт: сгенерированный клиент собирается, и его модели читают фикстуры-примеры по openapi.yaml.
// Ловит: расхождение фикстур/бэкенда со схемой (новое обязательное поле, сменившийся enum, null там,
// где генератор ждёт значение) — то, что иначе всплывёт только в рантайме.
import 'package:built_collection/built_collection.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_api/odin_api.dart';

import '../support/fixtures.dart';

T _one<T>(String name) => fixtureOne<T>(name);
BuiltList<T> _list<T>(String name) => fixtureList<T>(name);

void main() {
  _search();
  _cards();
}

void _search() {
  test('test_search_response_fixture_deserializes_with_matches', () {
    final r = _one<SearchResponse>('search_response.json');
    expect(r.results, isNotEmpty);
    expect(r.results.first.matches.first.status, isNotNull);
    expect(r.parsed.must, isNotEmpty);
  });

  test('test_search_pending_fixture_has_pending_feature_with_request', () {
    final r = _one<SearchResponse>('search_pending.json');
    expect(r.pendingFeatures.single.requestId, 'req-ev-1');
  });

  test('test_reels_fixture_has_video_or_photos_on_every_reel', () {
    final r = _one<ReelsResponse>('reels_response.json');
    final photoOnly = r.results.first;
    expect(photoOnly.videoUrl, isNull);
    expect(photoOnly.photos.length, 3);
    final withVideo = r.results[1];
    expect(withVideo.videoUrl, endsWith('.webm'));
    expect(withVideo.photos, isNotEmpty);
  });
}

void _cards() {
  test('test_hotel_detail_fixtures_deserialize_units_and_conflict', () {
    final d = _one<HotelDetail>('hotel_detail.json');
    expect(d.units.where((u) => u.facadeSide != null), isNotEmpty);
    final c = _one<HotelDetail>('hotel_detail_conflict.json');
    final conflict = c.features.firstWhere((f) => f.hasConflict).conflict;
    expect(conflict!.values.length, greaterThanOrEqualTo(2));
  });

  test('test_other_fixtures_deserialize_without_errors', () {
    expect(_one<CompareResponse>('compare_response.json').rows, isNotEmpty);
    expect(_list<HotelierHotel>('hotelier_hotels.json'), isNotEmpty);
    expect(_list<HotelierQuestion>('hotelier_questions.json'), hasLength(2));
    expect(_one<HotelierQuestion>('hotelier_question_answered.json').parsed, isNotNull);
    expect(_list<FeatureValueView>('hotelier_facts.json'), isNotEmpty);
    expect(_list<FeatureInfo>('features.json'), isNotEmpty);
    expect(_one<FeatureProgress>('feature_progress.json').total, 412);
    expect(_one<SystemStatus>('status_degraded.json').components, hasLength(3));
    expect(_one<NewFeatureAccepted>('new_feature_accepted.json').reused, false);
  });
}
