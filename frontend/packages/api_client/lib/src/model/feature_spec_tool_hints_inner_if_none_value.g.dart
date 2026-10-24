// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_tool_hints_inner_if_none_value.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureSpecToolHintsInnerIfNoneValue
    extends FeatureSpecToolHintsInnerIfNoneValue {
  @override
  final AnyOf anyOf;

  factory _$FeatureSpecToolHintsInnerIfNoneValue(
          [void Function(FeatureSpecToolHintsInnerIfNoneValueBuilder)?
              updates]) =>
      (FeatureSpecToolHintsInnerIfNoneValueBuilder()..update(updates))._build();

  _$FeatureSpecToolHintsInnerIfNoneValue._({required this.anyOf}) : super._();
  @override
  FeatureSpecToolHintsInnerIfNoneValue rebuild(
          void Function(FeatureSpecToolHintsInnerIfNoneValueBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecToolHintsInnerIfNoneValueBuilder toBuilder() =>
      FeatureSpecToolHintsInnerIfNoneValueBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecToolHintsInnerIfNoneValue &&
        anyOf == other.anyOf;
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
    return (newBuiltValueToStringHelper(r'FeatureSpecToolHintsInnerIfNoneValue')
          ..add('anyOf', anyOf))
        .toString();
  }
}

class FeatureSpecToolHintsInnerIfNoneValueBuilder
    implements
        Builder<FeatureSpecToolHintsInnerIfNoneValue,
            FeatureSpecToolHintsInnerIfNoneValueBuilder> {
  _$FeatureSpecToolHintsInnerIfNoneValue? _$v;

  AnyOf? _anyOf;
  AnyOf? get anyOf => _$this._anyOf;
  set anyOf(AnyOf? anyOf) => _$this._anyOf = anyOf;

  FeatureSpecToolHintsInnerIfNoneValueBuilder() {
    FeatureSpecToolHintsInnerIfNoneValue._defaults(this);
  }

  FeatureSpecToolHintsInnerIfNoneValueBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _anyOf = $v.anyOf;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecToolHintsInnerIfNoneValue other) {
    _$v = other as _$FeatureSpecToolHintsInnerIfNoneValue;
  }

  @override
  void update(
      void Function(FeatureSpecToolHintsInnerIfNoneValueBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecToolHintsInnerIfNoneValue build() => _build();

  _$FeatureSpecToolHintsInnerIfNoneValue _build() {
    final _$result = _$v ??
        _$FeatureSpecToolHintsInnerIfNoneValue._(
          anyOf: BuiltValueNullFieldError.checkNotNull(
              anyOf, r'FeatureSpecToolHintsInnerIfNoneValue', 'anyOf'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
