// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_query_default_value.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureSpecQueryDefaultValue extends FeatureSpecQueryDefaultValue {
  @override
  final AnyOf anyOf;

  factory _$FeatureSpecQueryDefaultValue(
          [void Function(FeatureSpecQueryDefaultValueBuilder)? updates]) =>
      (FeatureSpecQueryDefaultValueBuilder()..update(updates))._build();

  _$FeatureSpecQueryDefaultValue._({required this.anyOf}) : super._();
  @override
  FeatureSpecQueryDefaultValue rebuild(
          void Function(FeatureSpecQueryDefaultValueBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecQueryDefaultValueBuilder toBuilder() =>
      FeatureSpecQueryDefaultValueBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecQueryDefaultValue && anyOf == other.anyOf;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, anyOf.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecQueryDefaultValue')
          ..add('anyOf', anyOf))
        .toString();
  }
}

class FeatureSpecQueryDefaultValueBuilder
    implements
        Builder<FeatureSpecQueryDefaultValue,
            FeatureSpecQueryDefaultValueBuilder> {
  _$FeatureSpecQueryDefaultValue? _$v;

  AnyOf? _anyOf;
  AnyOf? get anyOf => _$this._anyOf;
  set anyOf(AnyOf? anyOf) => _$this._anyOf = anyOf;

  FeatureSpecQueryDefaultValueBuilder() {
    FeatureSpecQueryDefaultValue._defaults(this);
  }

  FeatureSpecQueryDefaultValueBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _anyOf = $v.anyOf;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecQueryDefaultValue other) {
    _$v = other as _$FeatureSpecQueryDefaultValue;
  }

  @override
  void update(void Function(FeatureSpecQueryDefaultValueBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecQueryDefaultValue build() => _build();

  _$FeatureSpecQueryDefaultValue _build() {
    final _$result = _$v ??
        _$FeatureSpecQueryDefaultValue._(
          anyOf: BuiltValueNullFieldError.checkNotNull(
              anyOf, r'FeatureSpecQueryDefaultValue', 'anyOf'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
