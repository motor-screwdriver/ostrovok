// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'asked_fact.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const AskedFactStatusEnum _$askedFactStatusEnum_known =
    const AskedFactStatusEnum._('known');
const AskedFactStatusEnum _$askedFactStatusEnum_unknown =
    const AskedFactStatusEnum._('unknown');
const AskedFactStatusEnum _$askedFactStatusEnum_conflict =
    const AskedFactStatusEnum._('conflict');
const AskedFactStatusEnum _$askedFactStatusEnum_stale =
    const AskedFactStatusEnum._('stale');

AskedFactStatusEnum _$askedFactStatusEnumValueOf(String name) {
  switch (name) {
    case 'known':
      return _$askedFactStatusEnum_known;
    case 'unknown':
      return _$askedFactStatusEnum_unknown;
    case 'conflict':
      return _$askedFactStatusEnum_conflict;
    case 'stale':
      return _$askedFactStatusEnum_stale;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<AskedFactStatusEnum> _$askedFactStatusEnumValues =
    BuiltSet<AskedFactStatusEnum>(const <AskedFactStatusEnum>[
  _$askedFactStatusEnum_known,
  _$askedFactStatusEnum_unknown,
  _$askedFactStatusEnum_conflict,
  _$askedFactStatusEnum_stale,
]);

Serializer<AskedFactStatusEnum> _$askedFactStatusEnumSerializer =
    _$AskedFactStatusEnumSerializer();

class _$AskedFactStatusEnumSerializer
    implements PrimitiveSerializer<AskedFactStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'known': 'known',
    'unknown': 'unknown',
    'conflict': 'conflict',
    'stale': 'stale',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'known': 'known',
    'unknown': 'unknown',
    'conflict': 'conflict',
    'stale': 'stale',
  };

  @override
  final Iterable<Type> types = const <Type>[AskedFactStatusEnum];
  @override
  final String wireName = 'AskedFactStatusEnum';

  @override
  Object serialize(Serializers serializers, AskedFactStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  AskedFactStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      AskedFactStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$AskedFact extends AskedFact {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final JsonObject? value;
  @override
  final String? valueUnit;
  @override
  final String? unitLabel;
  @override
  final AskedFactStatusEnum status;

  factory _$AskedFact([void Function(AskedFactBuilder)? updates]) =>
      (AskedFactBuilder()..update(updates))._build();

  _$AskedFact._(
      {required this.featureCode,
      required this.title,
      this.value,
      this.valueUnit,
      this.unitLabel,
      required this.status})
      : super._();
  @override
  AskedFact rebuild(void Function(AskedFactBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AskedFactBuilder toBuilder() => AskedFactBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AskedFact &&
        featureCode == other.featureCode &&
        title == other.title &&
        value == other.value &&
        valueUnit == other.valueUnit &&
        unitLabel == other.unitLabel &&
        status == other.status;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, valueUnit.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AskedFact')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('value', value)
          ..add('valueUnit', valueUnit)
          ..add('unitLabel', unitLabel)
          ..add('status', status))
        .toString();
  }
}

class AskedFactBuilder implements Builder<AskedFact, AskedFactBuilder> {
  _$AskedFact? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  String? _valueUnit;
  String? get valueUnit => _$this._valueUnit;
  set valueUnit(String? valueUnit) => _$this._valueUnit = valueUnit;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(String? unitLabel) => _$this._unitLabel = unitLabel;

  AskedFactStatusEnum? _status;
  AskedFactStatusEnum? get status => _$this._status;
  set status(AskedFactStatusEnum? status) => _$this._status = status;

  AskedFactBuilder() {
    AskedFact._defaults(this);
  }

  AskedFactBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _value = $v.value;
      _valueUnit = $v.valueUnit;
      _unitLabel = $v.unitLabel;
      _status = $v.status;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AskedFact other) {
    _$v = other as _$AskedFact;
  }

  @override
  void update(void Function(AskedFactBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AskedFact build() => _build();

  _$AskedFact _build() {
    final _$result = _$v ??
        _$AskedFact._(
          featureCode: BuiltValueNullFieldError.checkNotNull(
              featureCode, r'AskedFact', 'featureCode'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'AskedFact', 'title'),
          value: value,
          valueUnit: valueUnit,
          unitLabel: unitLabel,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'AskedFact', 'status'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
