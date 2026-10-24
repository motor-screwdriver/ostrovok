// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'conflict_value.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ConflictValue extends ConflictValue {
  @override
  final JsonObject? value;
  @override
  final String source_;
  @override
  final String method;
  @override
  final num confidence;
  @override
  final String observationId;

  factory _$ConflictValue([void Function(ConflictValueBuilder)? updates]) =>
      (ConflictValueBuilder()..update(updates))._build();

  _$ConflictValue._(
      {this.value,
      required this.source_,
      required this.method,
      required this.confidence,
      required this.observationId})
      : super._();
  @override
  ConflictValue rebuild(void Function(ConflictValueBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ConflictValueBuilder toBuilder() => ConflictValueBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ConflictValue &&
        value == other.value &&
        source_ == other.source_ &&
        method == other.method &&
        confidence == other.confidence &&
        observationId == other.observationId;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, source_.hashCode);
    _$hash = $jc(_$hash, method.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, observationId.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ConflictValue')
          ..add('value', value)
          ..add('source_', source_)
          ..add('method', method)
          ..add('confidence', confidence)
          ..add('observationId', observationId))
        .toString();
  }
}

class ConflictValueBuilder
    implements Builder<ConflictValue, ConflictValueBuilder> {
  _$ConflictValue? _$v;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  String? _source_;
  String? get source_ => _$this._source_;
  set source_(String? source_) => _$this._source_ = source_;

  String? _method;
  String? get method => _$this._method;
  set method(String? method) => _$this._method = method;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(num? confidence) => _$this._confidence = confidence;

  String? _observationId;
  String? get observationId => _$this._observationId;
  set observationId(String? observationId) =>
      _$this._observationId = observationId;

  ConflictValueBuilder() {
    ConflictValue._defaults(this);
  }

  ConflictValueBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _value = $v.value;
      _source_ = $v.source_;
      _method = $v.method;
      _confidence = $v.confidence;
      _observationId = $v.observationId;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ConflictValue other) {
    _$v = other as _$ConflictValue;
  }

  @override
  void update(void Function(ConflictValueBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ConflictValue build() => _build();

  _$ConflictValue _build() {
    final _$result = _$v ??
        _$ConflictValue._(
          value: value,
          source_: BuiltValueNullFieldError.checkNotNull(
              source_, r'ConflictValue', 'source_'),
          method: BuiltValueNullFieldError.checkNotNull(
              method, r'ConflictValue', 'method'),
          confidence: BuiltValueNullFieldError.checkNotNull(
              confidence, r'ConflictValue', 'confidence'),
          observationId: BuiltValueNullFieldError.checkNotNull(
              observationId, r'ConflictValue', 'observationId'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
