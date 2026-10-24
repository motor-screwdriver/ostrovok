// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_info_coverage.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureInfoCoverage extends FeatureInfoCoverage {
  @override
  final int unitsTotal;
  @override
  final int known;
  @override
  final int unknown;
  @override
  final int conflict;
  @override
  final int stale;

  factory _$FeatureInfoCoverage(
          [void Function(FeatureInfoCoverageBuilder)? updates]) =>
      (FeatureInfoCoverageBuilder()..update(updates))._build();

  _$FeatureInfoCoverage._(
      {required this.unitsTotal,
      required this.known,
      required this.unknown,
      required this.conflict,
      required this.stale})
      : super._();
  @override
  FeatureInfoCoverage rebuild(
          void Function(FeatureInfoCoverageBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureInfoCoverageBuilder toBuilder() =>
      FeatureInfoCoverageBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureInfoCoverage &&
        unitsTotal == other.unitsTotal &&
        known == other.known &&
        unknown == other.unknown &&
        conflict == other.conflict &&
        stale == other.stale;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, unitsTotal.hashCode);
    _$hash = $jc(_$hash, known.hashCode);
    _$hash = $jc(_$hash, unknown.hashCode);
    _$hash = $jc(_$hash, conflict.hashCode);
    _$hash = $jc(_$hash, stale.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureInfoCoverage')
          ..add('unitsTotal', unitsTotal)
          ..add('known', known)
          ..add('unknown', unknown)
          ..add('conflict', conflict)
          ..add('stale', stale))
        .toString();
  }
}

class FeatureInfoCoverageBuilder
    implements Builder<FeatureInfoCoverage, FeatureInfoCoverageBuilder> {
  _$FeatureInfoCoverage? _$v;

  int? _unitsTotal;
  int? get unitsTotal => _$this._unitsTotal;
  set unitsTotal(int? unitsTotal) => _$this._unitsTotal = unitsTotal;

  int? _known;
  int? get known => _$this._known;
  set known(int? known) => _$this._known = known;

  int? _unknown;
  int? get unknown => _$this._unknown;
  set unknown(int? unknown) => _$this._unknown = unknown;

  int? _conflict;
  int? get conflict => _$this._conflict;
  set conflict(int? conflict) => _$this._conflict = conflict;

  int? _stale;
  int? get stale => _$this._stale;
  set stale(int? stale) => _$this._stale = stale;

  FeatureInfoCoverageBuilder() {
    FeatureInfoCoverage._defaults(this);
  }

  FeatureInfoCoverageBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _unitsTotal = $v.unitsTotal;
      _known = $v.known;
      _unknown = $v.unknown;
      _conflict = $v.conflict;
      _stale = $v.stale;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureInfoCoverage other) {
    _$v = other as _$FeatureInfoCoverage;
  }

  @override
  void update(void Function(FeatureInfoCoverageBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureInfoCoverage build() => _build();

  _$FeatureInfoCoverage _build() {
    final _$result = _$v ??
        _$FeatureInfoCoverage._(
          unitsTotal: BuiltValueNullFieldError.checkNotNull(
              unitsTotal, r'FeatureInfoCoverage', 'unitsTotal'),
          known: BuiltValueNullFieldError.checkNotNull(
              known, r'FeatureInfoCoverage', 'known'),
          unknown: BuiltValueNullFieldError.checkNotNull(
              unknown, r'FeatureInfoCoverage', 'unknown'),
          conflict: BuiltValueNullFieldError.checkNotNull(
              conflict, r'FeatureInfoCoverage', 'conflict'),
          stale: BuiltValueNullFieldError.checkNotNull(
              stale, r'FeatureInfoCoverage', 'stale'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
