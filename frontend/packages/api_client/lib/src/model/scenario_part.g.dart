// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'scenario_part.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const ScenarioPartStatusEnum _$scenarioPartStatusEnum_known =
    const ScenarioPartStatusEnum._('known');
const ScenarioPartStatusEnum _$scenarioPartStatusEnum_stale =
    const ScenarioPartStatusEnum._('stale');
const ScenarioPartStatusEnum _$scenarioPartStatusEnum_conflict =
    const ScenarioPartStatusEnum._('conflict');
const ScenarioPartStatusEnum _$scenarioPartStatusEnum_unknown =
    const ScenarioPartStatusEnum._('unknown');

ScenarioPartStatusEnum _$scenarioPartStatusEnumValueOf(String name) {
  switch (name) {
    case 'known':
      return _$scenarioPartStatusEnum_known;
    case 'stale':
      return _$scenarioPartStatusEnum_stale;
    case 'conflict':
      return _$scenarioPartStatusEnum_conflict;
    case 'unknown':
      return _$scenarioPartStatusEnum_unknown;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<ScenarioPartStatusEnum> _$scenarioPartStatusEnumValues =
    BuiltSet<ScenarioPartStatusEnum>(const <ScenarioPartStatusEnum>[
  _$scenarioPartStatusEnum_known,
  _$scenarioPartStatusEnum_stale,
  _$scenarioPartStatusEnum_conflict,
  _$scenarioPartStatusEnum_unknown,
]);

Serializer<ScenarioPartStatusEnum> _$scenarioPartStatusEnumSerializer =
    _$ScenarioPartStatusEnumSerializer();

class _$ScenarioPartStatusEnumSerializer
    implements PrimitiveSerializer<ScenarioPartStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'known': 'known',
    'stale': 'stale',
    'conflict': 'conflict',
    'unknown': 'unknown',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'known': 'known',
    'stale': 'stale',
    'conflict': 'conflict',
    'unknown': 'unknown',
  };

  @override
  final Iterable<Type> types = const <Type>[ScenarioPartStatusEnum];
  @override
  final String wireName = 'ScenarioPartStatusEnum';

  @override
  Object serialize(Serializers serializers, ScenarioPartStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  ScenarioPartStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      ScenarioPartStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$ScenarioPart extends ScenarioPart {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final ScenarioPartStatusEnum status;
  @override
  final JsonObject? value;
  @override
  final num confidence;
  @override
  final String? unitLabel;

  factory _$ScenarioPart([void Function(ScenarioPartBuilder)? updates]) =>
      (ScenarioPartBuilder()..update(updates))._build();

  _$ScenarioPart._(
      {required this.featureCode,
      required this.title,
      required this.status,
      this.value,
      required this.confidence,
      this.unitLabel})
      : super._();
  @override
  ScenarioPart rebuild(void Function(ScenarioPartBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ScenarioPartBuilder toBuilder() => ScenarioPartBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ScenarioPart &&
        featureCode == other.featureCode &&
        title == other.title &&
        status == other.status &&
        value == other.value &&
        confidence == other.confidence &&
        unitLabel == other.unitLabel;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ScenarioPart')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('status', status)
          ..add('value', value)
          ..add('confidence', confidence)
          ..add('unitLabel', unitLabel))
        .toString();
  }
}

class ScenarioPartBuilder
    implements Builder<ScenarioPart, ScenarioPartBuilder> {
  _$ScenarioPart? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  ScenarioPartStatusEnum? _status;
  ScenarioPartStatusEnum? get status => _$this._status;
  set status(ScenarioPartStatusEnum? status) => _$this._status = status;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(num? confidence) => _$this._confidence = confidence;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(String? unitLabel) => _$this._unitLabel = unitLabel;

  ScenarioPartBuilder() {
    ScenarioPart._defaults(this);
  }

  ScenarioPartBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _status = $v.status;
      _value = $v.value;
      _confidence = $v.confidence;
      _unitLabel = $v.unitLabel;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ScenarioPart other) {
    _$v = other as _$ScenarioPart;
  }

  @override
  void update(void Function(ScenarioPartBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ScenarioPart build() => _build();

  _$ScenarioPart _build() {
    final _$result = _$v ??
        _$ScenarioPart._(
          featureCode: BuiltValueNullFieldError.checkNotNull(
              featureCode, r'ScenarioPart', 'featureCode'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'ScenarioPart', 'title'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'ScenarioPart', 'status'),
          value: value,
          confidence: BuiltValueNullFieldError.checkNotNull(
              confidence, r'ScenarioPart', 'confidence'),
          unitLabel: unitLabel,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
