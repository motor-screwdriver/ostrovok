// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'reel.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$Reel extends Reel {
  @override
  final HotelSummary hotel;
  @override
  final num score;
  @override
  final int? matchedCount;
  @override
  final int? totalConditions;
  @override
  final int? independentlyVerifiedCount;
  @override
  final BuiltList<FeatureMatch> matches;
  @override
  final BuiltList<AttentionWarning>? attention;
  @override
  final Explanation explanation;
  @override
  final String? videoUrl;
  @override
  final BuiltList<Media> photos;

  factory _$Reel([void Function(ReelBuilder)? updates]) =>
      (ReelBuilder()..update(updates))._build();

  _$Reel._(
      {required this.hotel,
      required this.score,
      this.matchedCount,
      this.totalConditions,
      this.independentlyVerifiedCount,
      required this.matches,
      this.attention,
      required this.explanation,
      this.videoUrl,
      required this.photos})
      : super._();
  @override
  Reel rebuild(void Function(ReelBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ReelBuilder toBuilder() => ReelBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Reel &&
        hotel == other.hotel &&
        score == other.score &&
        matchedCount == other.matchedCount &&
        totalConditions == other.totalConditions &&
        independentlyVerifiedCount == other.independentlyVerifiedCount &&
        matches == other.matches &&
        attention == other.attention &&
        explanation == other.explanation &&
        videoUrl == other.videoUrl &&
        photos == other.photos;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotel.hashCode);
    _$hash = $jc(_$hash, score.hashCode);
    _$hash = $jc(_$hash, matchedCount.hashCode);
    _$hash = $jc(_$hash, totalConditions.hashCode);
    _$hash = $jc(_$hash, independentlyVerifiedCount.hashCode);
    _$hash = $jc(_$hash, matches.hashCode);
    _$hash = $jc(_$hash, attention.hashCode);
    _$hash = $jc(_$hash, explanation.hashCode);
    _$hash = $jc(_$hash, videoUrl.hashCode);
    _$hash = $jc(_$hash, photos.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Reel')
          ..add('hotel', hotel)
          ..add('score', score)
          ..add('matchedCount', matchedCount)
          ..add('totalConditions', totalConditions)
          ..add('independentlyVerifiedCount', independentlyVerifiedCount)
          ..add('matches', matches)
          ..add('attention', attention)
          ..add('explanation', explanation)
          ..add('videoUrl', videoUrl)
          ..add('photos', photos))
        .toString();
  }
}

class ReelBuilder implements Builder<Reel, ReelBuilder> {
  _$Reel? _$v;

  HotelSummaryBuilder? _hotel;
  HotelSummaryBuilder get hotel => _$this._hotel ??= HotelSummaryBuilder();
  set hotel(HotelSummaryBuilder? hotel) => _$this._hotel = hotel;

  num? _score;
  num? get score => _$this._score;
  set score(num? score) => _$this._score = score;

  int? _matchedCount;
  int? get matchedCount => _$this._matchedCount;
  set matchedCount(int? matchedCount) => _$this._matchedCount = matchedCount;

  int? _totalConditions;
  int? get totalConditions => _$this._totalConditions;
  set totalConditions(int? totalConditions) =>
      _$this._totalConditions = totalConditions;

  int? _independentlyVerifiedCount;
  int? get independentlyVerifiedCount => _$this._independentlyVerifiedCount;
  set independentlyVerifiedCount(int? independentlyVerifiedCount) =>
      _$this._independentlyVerifiedCount = independentlyVerifiedCount;

  ListBuilder<FeatureMatch>? _matches;
  ListBuilder<FeatureMatch> get matches =>
      _$this._matches ??= ListBuilder<FeatureMatch>();
  set matches(ListBuilder<FeatureMatch>? matches) => _$this._matches = matches;

  ListBuilder<AttentionWarning>? _attention;
  ListBuilder<AttentionWarning> get attention =>
      _$this._attention ??= ListBuilder<AttentionWarning>();
  set attention(ListBuilder<AttentionWarning>? attention) =>
      _$this._attention = attention;

  ExplanationBuilder? _explanation;
  ExplanationBuilder get explanation =>
      _$this._explanation ??= ExplanationBuilder();
  set explanation(ExplanationBuilder? explanation) =>
      _$this._explanation = explanation;

  String? _videoUrl;
  String? get videoUrl => _$this._videoUrl;
  set videoUrl(String? videoUrl) => _$this._videoUrl = videoUrl;

  ListBuilder<Media>? _photos;
  ListBuilder<Media> get photos => _$this._photos ??= ListBuilder<Media>();
  set photos(ListBuilder<Media>? photos) => _$this._photos = photos;

  ReelBuilder() {
    Reel._defaults(this);
  }

  ReelBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotel = $v.hotel.toBuilder();
      _score = $v.score;
      _matchedCount = $v.matchedCount;
      _totalConditions = $v.totalConditions;
      _independentlyVerifiedCount = $v.independentlyVerifiedCount;
      _matches = $v.matches.toBuilder();
      _attention = $v.attention?.toBuilder();
      _explanation = $v.explanation.toBuilder();
      _videoUrl = $v.videoUrl;
      _photos = $v.photos.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Reel other) {
    _$v = other as _$Reel;
  }

  @override
  void update(void Function(ReelBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Reel build() => _build();

  _$Reel _build() {
    _$Reel _$result;
    try {
      _$result = _$v ??
          _$Reel._(
            hotel: hotel.build(),
            score:
                BuiltValueNullFieldError.checkNotNull(score, r'Reel', 'score'),
            matchedCount: matchedCount,
            totalConditions: totalConditions,
            independentlyVerifiedCount: independentlyVerifiedCount,
            matches: matches.build(),
            attention: _attention?.build(),
            explanation: explanation.build(),
            videoUrl: videoUrl,
            photos: photos.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotel';
        hotel.build();

        _$failedField = 'matches';
        matches.build();
        _$failedField = 'attention';
        _attention?.build();
        _$failedField = 'explanation';
        explanation.build();

        _$failedField = 'photos';
        photos.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(r'Reel', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
