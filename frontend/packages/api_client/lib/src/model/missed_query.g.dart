// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'missed_query.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MissedQuery extends MissedQuery {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final int timesAsked;
  @override
  final String lastQuery;
  @override
  final DateTime lastAt;

  factory _$MissedQuery([void Function(MissedQueryBuilder)? updates]) =>
      (MissedQueryBuilder()..update(updates))._build();

  _$MissedQuery._(
      {required this.featureCode,
      required this.title,
      required this.timesAsked,
      required this.lastQuery,
      required this.lastAt})
      : super._();
  @override
  MissedQuery rebuild(void Function(MissedQueryBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MissedQueryBuilder toBuilder() => MissedQueryBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MissedQuery &&
        featureCode == other.featureCode &&
        title == other.title &&
        timesAsked == other.timesAsked &&
        lastQuery == other.lastQuery &&
        lastAt == other.lastAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, timesAsked.hashCode);
    _$hash = $jc(_$hash, lastQuery.hashCode);
    _$hash = $jc(_$hash, lastAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MissedQuery')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('timesAsked', timesAsked)
          ..add('lastQuery', lastQuery)
          ..add('lastAt', lastAt))
        .toString();
  }
}

class MissedQueryBuilder implements Builder<MissedQuery, MissedQueryBuilder> {
  _$MissedQuery? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  int? _timesAsked;
  int? get timesAsked => _$this._timesAsked;
  set timesAsked(int? timesAsked) => _$this._timesAsked = timesAsked;

  String? _lastQuery;
  String? get lastQuery => _$this._lastQuery;
  set lastQuery(String? lastQuery) => _$this._lastQuery = lastQuery;

  DateTime? _lastAt;
  DateTime? get lastAt => _$this._lastAt;
  set lastAt(DateTime? lastAt) => _$this._lastAt = lastAt;

  MissedQueryBuilder() {
    MissedQuery._defaults(this);
  }

  MissedQueryBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _timesAsked = $v.timesAsked;
      _lastQuery = $v.lastQuery;
      _lastAt = $v.lastAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MissedQuery other) {
    _$v = other as _$MissedQuery;
  }

  @override
  void update(void Function(MissedQueryBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MissedQuery build() => _build();

  _$MissedQuery _build() {
    final _$result = _$v ??
        _$MissedQuery._(
          featureCode: BuiltValueNullFieldError.checkNotNull(
              featureCode, r'MissedQuery', 'featureCode'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'MissedQuery', 'title'),
          timesAsked: BuiltValueNullFieldError.checkNotNull(
              timesAsked, r'MissedQuery', 'timesAsked'),
          lastQuery: BuiltValueNullFieldError.checkNotNull(
              lastQuery, r'MissedQuery', 'lastQuery'),
          lastAt: BuiltValueNullFieldError.checkNotNull(
              lastAt, r'MissedQuery', 'lastAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
