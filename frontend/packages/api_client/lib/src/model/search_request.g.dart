// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'search_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SearchRequest extends SearchRequest {
  @override
  final String query;
  @override
  final int? limit;
  @override
  final Date? dateFrom;
  @override
  final Date? dateTo;
  @override
  final bool? createMissingFeatures;

  factory _$SearchRequest([void Function(SearchRequestBuilder)? updates]) =>
      (SearchRequestBuilder()..update(updates))._build();

  _$SearchRequest._(
      {required this.query,
      this.limit,
      this.dateFrom,
      this.dateTo,
      this.createMissingFeatures})
      : super._();
  @override
  SearchRequest rebuild(void Function(SearchRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SearchRequestBuilder toBuilder() => SearchRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SearchRequest &&
        query == other.query &&
        limit == other.limit &&
        dateFrom == other.dateFrom &&
        dateTo == other.dateTo &&
        createMissingFeatures == other.createMissingFeatures;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, query.hashCode);
    _$hash = $jc(_$hash, limit.hashCode);
    _$hash = $jc(_$hash, dateFrom.hashCode);
    _$hash = $jc(_$hash, dateTo.hashCode);
    _$hash = $jc(_$hash, createMissingFeatures.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SearchRequest')
          ..add('query', query)
          ..add('limit', limit)
          ..add('dateFrom', dateFrom)
          ..add('dateTo', dateTo)
          ..add('createMissingFeatures', createMissingFeatures))
        .toString();
  }
}

class SearchRequestBuilder
    implements Builder<SearchRequest, SearchRequestBuilder> {
  _$SearchRequest? _$v;

  String? _query;
  String? get query => _$this._query;
  set query(String? query) => _$this._query = query;

  int? _limit;
  int? get limit => _$this._limit;
  set limit(int? limit) => _$this._limit = limit;

  Date? _dateFrom;
  Date? get dateFrom => _$this._dateFrom;
  set dateFrom(Date? dateFrom) => _$this._dateFrom = dateFrom;

  Date? _dateTo;
  Date? get dateTo => _$this._dateTo;
  set dateTo(Date? dateTo) => _$this._dateTo = dateTo;

  bool? _createMissingFeatures;
  bool? get createMissingFeatures => _$this._createMissingFeatures;
  set createMissingFeatures(bool? createMissingFeatures) =>
      _$this._createMissingFeatures = createMissingFeatures;

  SearchRequestBuilder() {
    SearchRequest._defaults(this);
  }

  SearchRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _query = $v.query;
      _limit = $v.limit;
      _dateFrom = $v.dateFrom;
      _dateTo = $v.dateTo;
      _createMissingFeatures = $v.createMissingFeatures;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SearchRequest other) {
    _$v = other as _$SearchRequest;
  }

  @override
  void update(void Function(SearchRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SearchRequest build() => _build();

  _$SearchRequest _build() {
    final _$result = _$v ??
        _$SearchRequest._(
          query: BuiltValueNullFieldError.checkNotNull(
              query, r'SearchRequest', 'query'),
          limit: limit,
          dateFrom: dateFrom,
          dateTo: dateTo,
          createMissingFeatures: createMissingFeatures,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
