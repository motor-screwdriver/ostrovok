// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_info.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureInfo extends FeatureInfo {
  @override
  final FeatureSpec spec;
  @override
  final FeatureInfoCoverage coverage;

  factory _$FeatureInfo([void Function(FeatureInfoBuilder)? updates]) =>
      (FeatureInfoBuilder()..update(updates))._build();

  _$FeatureInfo._({required this.spec, required this.coverage}) : super._();
  @override
  FeatureInfo rebuild(void Function(FeatureInfoBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureInfoBuilder toBuilder() => FeatureInfoBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureInfo &&
        spec == other.spec &&
        coverage == other.coverage;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, spec.hashCode);
    _$hash = $jc(_$hash, coverage.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureInfo')
          ..add('spec', spec)
          ..add('coverage', coverage))
        .toString();
  }
}

class FeatureInfoBuilder implements Builder<FeatureInfo, FeatureInfoBuilder> {
  _$FeatureInfo? _$v;

  FeatureSpecBuilder? _spec;
  FeatureSpecBuilder get spec => _$this._spec ??= FeatureSpecBuilder();
  set spec(FeatureSpecBuilder? spec) => _$this._spec = spec;

  FeatureInfoCoverageBuilder? _coverage;
  FeatureInfoCoverageBuilder get coverage =>
      _$this._coverage ??= FeatureInfoCoverageBuilder();
  set coverage(FeatureInfoCoverageBuilder? coverage) =>
      _$this._coverage = coverage;

  FeatureInfoBuilder() {
    FeatureInfo._defaults(this);
  }

  FeatureInfoBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _spec = $v.spec.toBuilder();
      _coverage = $v.coverage.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureInfo other) {
    _$v = other as _$FeatureInfo;
  }

  @override
  void update(void Function(FeatureInfoBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureInfo build() => _build();

  _$FeatureInfo _build() {
    _$FeatureInfo _$result;
    try {
      _$result = _$v ??
          _$FeatureInfo._(
            spec: spec.build(),
            coverage: coverage.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'spec';
        spec.build();
        _$failedField = 'coverage';
        coverage.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureInfo', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
