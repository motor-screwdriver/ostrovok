// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'fact_review.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FactReviewActionEnum _$factReviewActionEnum_confirm =
    const FactReviewActionEnum._('confirm');
const FactReviewActionEnum _$factReviewActionEnum_correct =
    const FactReviewActionEnum._('correct');

FactReviewActionEnum _$factReviewActionEnumValueOf(String name) {
  switch (name) {
    case 'confirm':
      return _$factReviewActionEnum_confirm;
    case 'correct':
      return _$factReviewActionEnum_correct;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FactReviewActionEnum> _$factReviewActionEnumValues =
    BuiltSet<FactReviewActionEnum>(const <FactReviewActionEnum>[
  _$factReviewActionEnum_confirm,
  _$factReviewActionEnum_correct,
]);

Serializer<FactReviewActionEnum> _$factReviewActionEnumSerializer =
    _$FactReviewActionEnumSerializer();

class _$FactReviewActionEnumSerializer
    implements PrimitiveSerializer<FactReviewActionEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'confirm': 'confirm',
    'correct': 'correct',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'confirm': 'confirm',
    'correct': 'correct',
  };

  @override
  final Iterable<Type> types = const <Type>[FactReviewActionEnum];
  @override
  final String wireName = 'FactReviewActionEnum';

  @override
  Object serialize(Serializers serializers, FactReviewActionEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FactReviewActionEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FactReviewActionEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FactReview extends FactReview {
  @override
  final FactReviewActionEnum action;
  @override
  final String? unitId;
  @override
  final int expectedVersion;
  @override
  final JsonObject? value;
  @override
  final String? text;

  factory _$FactReview([void Function(FactReviewBuilder)? updates]) =>
      (FactReviewBuilder()..update(updates))._build();

  _$FactReview._(
      {required this.action,
      this.unitId,
      required this.expectedVersion,
      this.value,
      this.text})
      : super._();
  @override
  FactReview rebuild(void Function(FactReviewBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FactReviewBuilder toBuilder() => FactReviewBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FactReview &&
        action == other.action &&
        unitId == other.unitId &&
        expectedVersion == other.expectedVersion &&
        value == other.value &&
        text == other.text;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, action.hashCode);
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, expectedVersion.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FactReview')
          ..add('action', action)
          ..add('unitId', unitId)
          ..add('expectedVersion', expectedVersion)
          ..add('value', value)
          ..add('text', text))
        .toString();
  }
}

class FactReviewBuilder implements Builder<FactReview, FactReviewBuilder> {
  _$FactReview? _$v;

  FactReviewActionEnum? _action;
  FactReviewActionEnum? get action => _$this._action;
  set action(FactReviewActionEnum? action) => _$this._action = action;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(String? unitId) => _$this._unitId = unitId;

  int? _expectedVersion;
  int? get expectedVersion => _$this._expectedVersion;
  set expectedVersion(int? expectedVersion) =>
      _$this._expectedVersion = expectedVersion;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  FactReviewBuilder() {
    FactReview._defaults(this);
  }

  FactReviewBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _action = $v.action;
      _unitId = $v.unitId;
      _expectedVersion = $v.expectedVersion;
      _value = $v.value;
      _text = $v.text;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FactReview other) {
    _$v = other as _$FactReview;
  }

  @override
  void update(void Function(FactReviewBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FactReview build() => _build();

  _$FactReview _build() {
    final _$result = _$v ??
        _$FactReview._(
          action: BuiltValueNullFieldError.checkNotNull(
              action, r'FactReview', 'action'),
          unitId: unitId,
          expectedVersion: BuiltValueNullFieldError.checkNotNull(
              expectedVersion, r'FactReview', 'expectedVersion'),
          value: value,
          text: text,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
