// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_ask_hotelier.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureSpecAskHotelier extends FeatureSpecAskHotelier {
  @override
  final String templateRu;
  @override
  final BuiltMap<String, String>? fields;
  @override
  final String valueField;

  factory _$FeatureSpecAskHotelier(
          [void Function(FeatureSpecAskHotelierBuilder)? updates]) =>
      (FeatureSpecAskHotelierBuilder()..update(updates))._build();

  _$FeatureSpecAskHotelier._(
      {required this.templateRu, this.fields, required this.valueField})
      : super._();
  @override
  FeatureSpecAskHotelier rebuild(
          void Function(FeatureSpecAskHotelierBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecAskHotelierBuilder toBuilder() =>
      FeatureSpecAskHotelierBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecAskHotelier &&
        templateRu == other.templateRu &&
        fields == other.fields &&
        valueField == other.valueField;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, templateRu.hashCode);
    _$hash = $jc(_$hash, fields.hashCode);
    _$hash = $jc(_$hash, valueField.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecAskHotelier')
          ..add('templateRu', templateRu)
          ..add('fields', fields)
          ..add('valueField', valueField))
        .toString();
  }
}

class FeatureSpecAskHotelierBuilder
    implements Builder<FeatureSpecAskHotelier, FeatureSpecAskHotelierBuilder> {
  _$FeatureSpecAskHotelier? _$v;

  String? _templateRu;
  String? get templateRu => _$this._templateRu;
  set templateRu(String? templateRu) => _$this._templateRu = templateRu;

  MapBuilder<String, String>? _fields;
  MapBuilder<String, String> get fields =>
      _$this._fields ??= MapBuilder<String, String>();
  set fields(MapBuilder<String, String>? fields) => _$this._fields = fields;

  String? _valueField;
  String? get valueField => _$this._valueField;
  set valueField(String? valueField) => _$this._valueField = valueField;

  FeatureSpecAskHotelierBuilder() {
    FeatureSpecAskHotelier._defaults(this);
  }

  FeatureSpecAskHotelierBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _templateRu = $v.templateRu;
      _fields = $v.fields?.toBuilder();
      _valueField = $v.valueField;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecAskHotelier other) {
    _$v = other as _$FeatureSpecAskHotelier;
  }

  @override
  void update(void Function(FeatureSpecAskHotelierBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecAskHotelier build() => _build();

  _$FeatureSpecAskHotelier _build() {
    _$FeatureSpecAskHotelier _$result;
    try {
      _$result = _$v ??
          _$FeatureSpecAskHotelier._(
            templateRu: BuiltValueNullFieldError.checkNotNull(
                templateRu, r'FeatureSpecAskHotelier', 'templateRu'),
            fields: _fields?.build(),
            valueField: BuiltValueNullFieldError.checkNotNull(
                valueField, r'FeatureSpecAskHotelier', 'valueField'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'fields';
        _fields?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpecAskHotelier', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
