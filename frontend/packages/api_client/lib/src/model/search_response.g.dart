// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'search_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SearchResponse extends SearchResponse {
  @override
  final String queryId;
  @override
  final String query;
  @override
  final ParsedQuery parsed;
  @override
  final BuiltList<SearchResult> results;
  @override
  final BuiltList<SearchResult>? needsVerification;
  @override
  final BuiltList<PendingFeature> pendingFeatures;
  @override
  final BuiltList<String> degraded;

  factory _$SearchResponse([void Function(SearchResponseBuilder)? updates]) =>
      (SearchResponseBuilder()..update(updates))._build();

  _$SearchResponse._(
      {required this.queryId,
      required this.query,
      required this.parsed,
      required this.results,
      this.needsVerification,
      required this.pendingFeatures,
      required this.degraded})
      : super._();
  @override
  SearchResponse rebuild(void Function(SearchResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SearchResponseBuilder toBuilder() => SearchResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SearchResponse &&
        queryId == other.queryId &&
        query == other.query &&
        parsed == other.parsed &&
        results == other.results &&
        needsVerification == other.needsVerification &&
        pendingFeatures == other.pendingFeatures &&
        degraded == other.degraded;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, queryId.hashCode);
    _$hash = $jc(_$hash, query.hashCode);
    _$hash = $jc(_$hash, parsed.hashCode);
    _$hash = $jc(_$hash, results.hashCode);
    _$hash = $jc(_$hash, needsVerification.hashCode);
    _$hash = $jc(_$hash, pendingFeatures.hashCode);
    _$hash = $jc(_$hash, degraded.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SearchResponse')
          ..add('queryId', queryId)
          ..add('query', query)
          ..add('parsed', parsed)
          ..add('results', results)
          ..add('needsVerification', needsVerification)
          ..add('pendingFeatures', pendingFeatures)
          ..add('degraded', degraded))
        .toString();
  }
}

class SearchResponseBuilder
    implements Builder<SearchResponse, SearchResponseBuilder> {
  _$SearchResponse? _$v;

  String? _queryId;
  String? get queryId => _$this._queryId;
  set queryId(String? queryId) => _$this._queryId = queryId;

  String? _query;
  String? get query => _$this._query;
  set query(String? query) => _$this._query = query;

  ParsedQueryBuilder? _parsed;
  ParsedQueryBuilder get parsed => _$this._parsed ??= ParsedQueryBuilder();
  set parsed(ParsedQueryBuilder? parsed) => _$this._parsed = parsed;

  ListBuilder<SearchResult>? _results;
  ListBuilder<SearchResult> get results =>
      _$this._results ??= ListBuilder<SearchResult>();
  set results(ListBuilder<SearchResult>? results) => _$this._results = results;

  ListBuilder<SearchResult>? _needsVerification;
  ListBuilder<SearchResult> get needsVerification =>
      _$this._needsVerification ??= ListBuilder<SearchResult>();
  set needsVerification(ListBuilder<SearchResult>? needsVerification) =>
      _$this._needsVerification = needsVerification;

  ListBuilder<PendingFeature>? _pendingFeatures;
  ListBuilder<PendingFeature> get pendingFeatures =>
      _$this._pendingFeatures ??= ListBuilder<PendingFeature>();
  set pendingFeatures(ListBuilder<PendingFeature>? pendingFeatures) =>
      _$this._pendingFeatures = pendingFeatures;

  ListBuilder<String>? _degraded;
  ListBuilder<String> get degraded =>
      _$this._degraded ??= ListBuilder<String>();
  set degraded(ListBuilder<String>? degraded) => _$this._degraded = degraded;

  SearchResponseBuilder() {
    SearchResponse._defaults(this);
  }

  SearchResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _queryId = $v.queryId;
      _query = $v.query;
      _parsed = $v.parsed.toBuilder();
      _results = $v.results.toBuilder();
      _needsVerification = $v.needsVerification?.toBuilder();
      _pendingFeatures = $v.pendingFeatures.toBuilder();
      _degraded = $v.degraded.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SearchResponse other) {
    _$v = other as _$SearchResponse;
  }

  @override
  void update(void Function(SearchResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SearchResponse build() => _build();

  _$SearchResponse _build() {
    _$SearchResponse _$result;
    try {
      _$result = _$v ??
          _$SearchResponse._(
            queryId: BuiltValueNullFieldError.checkNotNull(
                queryId, r'SearchResponse', 'queryId'),
            query: BuiltValueNullFieldError.checkNotNull(
                query, r'SearchResponse', 'query'),
            parsed: parsed.build(),
            results: results.build(),
            needsVerification: _needsVerification?.build(),
            pendingFeatures: pendingFeatures.build(),
            degraded: degraded.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'parsed';
        parsed.build();
        _$failedField = 'results';
        results.build();
        _$failedField = 'needsVerification';
        _needsVerification?.build();
        _$failedField = 'pendingFeatures';
        pendingFeatures.build();
        _$failedField = 'degraded';
        degraded.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'SearchResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
