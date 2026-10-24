// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'search_result.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SearchResult extends SearchResult {
  @override
  final HotelSummary hotel;
  @override
  final num score;
  @override
  final BuiltList<FeatureMatch> matches;
  @override
  final Explanation explanation;

  factory _$SearchResult([void Function(SearchResultBuilder)? updates]) =>
      (SearchResultBuilder()..update(updates))._build();

  _$SearchResult._(
      {required this.hotel,
      required this.score,
      required this.matches,
      required this.explanation})
      : super._();
  @override
  SearchResult rebuild(void Function(SearchResultBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SearchResultBuilder toBuilder() => SearchResultBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SearchResult &&
        hotel == other.hotel &&
        score == other.score &&
        matches == other.matches &&
        explanation == other.explanation;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotel.hashCode);
    _$hash = $jc(_$hash, score.hashCode);
    _$hash = $jc(_$hash, matches.hashCode);
    _$hash = $jc(_$hash, explanation.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SearchResult')
          ..add('hotel', hotel)
          ..add('score', score)
          ..add('matches', matches)
          ..add('explanation', explanation))
        .toString();
  }
}

class SearchResultBuilder
    implements Builder<SearchResult, SearchResultBuilder> {
  _$SearchResult? _$v;

  HotelSummaryBuilder? _hotel;
  HotelSummaryBuilder get hotel => _$this._hotel ??= HotelSummaryBuilder();
  set hotel(HotelSummaryBuilder? hotel) => _$this._hotel = hotel;

  num? _score;
  num? get score => _$this._score;
  set score(num? score) => _$this._score = score;

  ListBuilder<FeatureMatch>? _matches;
  ListBuilder<FeatureMatch> get matches =>
      _$this._matches ??= ListBuilder<FeatureMatch>();
  set matches(ListBuilder<FeatureMatch>? matches) => _$this._matches = matches;

  ExplanationBuilder? _explanation;
  ExplanationBuilder get explanation =>
      _$this._explanation ??= ExplanationBuilder();
  set explanation(ExplanationBuilder? explanation) =>
      _$this._explanation = explanation;

  SearchResultBuilder() {
    SearchResult._defaults(this);
  }

  SearchResultBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotel = $v.hotel.toBuilder();
      _score = $v.score;
      _matches = $v.matches.toBuilder();
      _explanation = $v.explanation.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SearchResult other) {
    _$v = other as _$SearchResult;
  }

  @override
  void update(void Function(SearchResultBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SearchResult build() => _build();

  _$SearchResult _build() {
    _$SearchResult _$result;
    try {
      _$result = _$v ??
          _$SearchResult._(
            hotel: hotel.build(),
            score: BuiltValueNullFieldError.checkNotNull(
                score, r'SearchResult', 'score'),
            matches: matches.build(),
            explanation: explanation.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotel';
        hotel.build();

        _$failedField = 'matches';
        matches.build();
        _$failedField = 'explanation';
        explanation.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'SearchResult', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
