// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_tool_hints_inner_if_none.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureSpecToolHintsInnerIfNone
    extends FeatureSpecToolHintsInnerIfNone {
  @override
  final FeatureSpecToolHintsInnerIfNoneValue value;
  @override
  final BuiltMap<String, JsonObject?>? details;

  factory _$FeatureSpecToolHintsInnerIfNone(
          [void Function(FeatureSpecToolHintsInnerIfNoneBuilder)? updates]) =>
      (FeatureSpecToolHintsInnerIfNoneBuilder()..update(updates))._build();

  _$FeatureSpecToolHintsInnerIfNone._({required this.value, this.details})
      : super._();
  @override
  FeatureSpecToolHintsInnerIfNone rebuild(
          void Function(FeatureSpecToolHintsInnerIfNoneBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecToolHintsInnerIfNoneBuilder toBuilder() =>
      FeatureSpecToolHintsInnerIfNoneBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecToolHintsInnerIfNone &&
        value == other.value &&
        details == other.details;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, details.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecToolHintsInnerIfNone')
          ..add('value', value)
          ..add('details', details))
        .toString();
  }
}

class FeatureSpecToolHintsInnerIfNoneBuilder
    implements
        Builder<FeatureSpecToolHintsInnerIfNone,
            FeatureSpecToolHintsInnerIfNoneBuilder> {
  _$FeatureSpecToolHintsInnerIfNone? _$v;

  FeatureSpecToolHintsInnerIfNoneValueBuilder? _value;
  FeatureSpecToolHintsInnerIfNoneValueBuilder get value =>
      _$this._value ??= FeatureSpecToolHintsInnerIfNoneValueBuilder();
  set value(FeatureSpecToolHintsInnerIfNoneValueBuilder? value) =>
      _$this._value = value;

  MapBuilder<String, JsonObject?>? _details;
  MapBuilder<String, JsonObject?> get details =>
      _$this._details ??= MapBuilder<String, JsonObject?>();
  set details(MapBuilder<String, JsonObject?>? details) =>
      _$this._details = details;

  FeatureSpecToolHintsInnerIfNoneBuilder() {
    FeatureSpecToolHintsInnerIfNone._defaults(this);
  }

  FeatureSpecToolHintsInnerIfNoneBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _value = $v.value.toBuilder();
      _details = $v.details?.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecToolHintsInnerIfNone other) {
    _$v = other as _$FeatureSpecToolHintsInnerIfNone;
  }

  @override
  void update(void Function(FeatureSpecToolHintsInnerIfNoneBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecToolHintsInnerIfNone build() => _build();

  _$FeatureSpecToolHintsInnerIfNone _build() {
    _$FeatureSpecToolHintsInnerIfNone _$result;
    try {
      _$result = _$v ??
          _$FeatureSpecToolHintsInnerIfNone._(
            value: value.build(),
            details: _details?.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'value';
        value.build();
        _$failedField = 'details';
        _details?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpecToolHintsInnerIfNone', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
