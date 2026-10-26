// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_match.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureMatchStatusEnum _$featureMatchStatusEnum_match =
    const FeatureMatchStatusEnum._('match');
const FeatureMatchStatusEnum _$featureMatchStatusEnum_mismatch =
    const FeatureMatchStatusEnum._('mismatch');
const FeatureMatchStatusEnum _$featureMatchStatusEnum_unknown =
    const FeatureMatchStatusEnum._('unknown');
const FeatureMatchStatusEnum _$featureMatchStatusEnum_conflict =
    const FeatureMatchStatusEnum._('conflict');

FeatureMatchStatusEnum _$featureMatchStatusEnumValueOf(String name) {
  switch (name) {
    case 'match':
      return _$featureMatchStatusEnum_match;
    case 'mismatch':
      return _$featureMatchStatusEnum_mismatch;
    case 'unknown':
      return _$featureMatchStatusEnum_unknown;
    case 'conflict':
      return _$featureMatchStatusEnum_conflict;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureMatchStatusEnum> _$featureMatchStatusEnumValues =
    BuiltSet<FeatureMatchStatusEnum>(const <FeatureMatchStatusEnum>[
  _$featureMatchStatusEnum_match,
  _$featureMatchStatusEnum_mismatch,
  _$featureMatchStatusEnum_unknown,
  _$featureMatchStatusEnum_conflict,
]);

Serializer<FeatureMatchStatusEnum> _$featureMatchStatusEnumSerializer =
    _$FeatureMatchStatusEnumSerializer();

class _$FeatureMatchStatusEnumSerializer
    implements PrimitiveSerializer<FeatureMatchStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'match': 'match',
    'mismatch': 'mismatch',
    'unknown': 'unknown',
    'conflict': 'conflict',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'match': 'match',
    'mismatch': 'mismatch',
    'unknown': 'unknown',
    'conflict': 'conflict',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureMatchStatusEnum];
  @override
  final String wireName = 'FeatureMatchStatusEnum';

  @override
  Object serialize(Serializers serializers, FeatureMatchStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureMatchStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureMatchStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureMatch extends FeatureMatch {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final FeatureMatchStatusEnum status;
  @override
  final bool? required_;
  @override
  final JsonObject? value;
  @override
  final BuiltMap<String, JsonObject?>? details;
  @override
  final String? unit;
  @override
  final num confidence;
  @override
  final String? unitId;
  @override
  final String? unitLabel;
  @override
  final BuiltList<String> observationIds;
  @override
  final BuiltList<ScenarioPart>? parts;

  factory _$FeatureMatch([void Function(FeatureMatchBuilder)? updates]) =>
      (FeatureMatchBuilder()..update(updates))._build();

  _$FeatureMatch._(
      {required this.featureCode,
      required this.title,
      required this.status,
      this.required_,
      this.value,
      this.details,
      this.unit,
      required this.confidence,
      this.unitId,
      this.unitLabel,
      required this.observationIds,
      this.parts})
      : super._();
  @override
  FeatureMatch rebuild(void Function(FeatureMatchBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureMatchBuilder toBuilder() => FeatureMatchBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureMatch &&
        featureCode == other.featureCode &&
        title == other.title &&
        status == other.status &&
        required_ == other.required_ &&
        value == other.value &&
        details == other.details &&
        unit == other.unit &&
        confidence == other.confidence &&
        unitId == other.unitId &&
        unitLabel == other.unitLabel &&
        observationIds == other.observationIds &&
        parts == other.parts;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, required_.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, details.hashCode);
    _$hash = $jc(_$hash, unit.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jc(_$hash, observationIds.hashCode);
    _$hash = $jc(_$hash, parts.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureMatch')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('status', status)
          ..add('required_', required_)
          ..add('value', value)
          ..add('details', details)
          ..add('unit', unit)
          ..add('confidence', confidence)
          ..add('unitId', unitId)
          ..add('unitLabel', unitLabel)
          ..add('observationIds', observationIds)
          ..add('parts', parts))
        .toString();
  }
}

class FeatureMatchBuilder
    implements Builder<FeatureMatch, FeatureMatchBuilder> {
  _$FeatureMatch? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  FeatureMatchStatusEnum? _status;
  FeatureMatchStatusEnum? get status => _$this._status;
  set status(FeatureMatchStatusEnum? status) => _$this._status = status;

  bool? _required_;
  bool? get required_ => _$this._required_;
  set required_(bool? required_) => _$this._required_ = required_;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  MapBuilder<String, JsonObject?>? _details;
  MapBuilder<String, JsonObject?> get details =>
      _$this._details ??= MapBuilder<String, JsonObject?>();
  set details(MapBuilder<String, JsonObject?>? details) =>
      _$this._details = details;

  String? _unit;
  String? get unit => _$this._unit;
  set unit(String? unit) => _$this._unit = unit;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(num? confidence) => _$this._confidence = confidence;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(String? unitId) => _$this._unitId = unitId;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(String? unitLabel) => _$this._unitLabel = unitLabel;

  ListBuilder<String>? _observationIds;
  ListBuilder<String> get observationIds =>
      _$this._observationIds ??= ListBuilder<String>();
  set observationIds(ListBuilder<String>? observationIds) =>
      _$this._observationIds = observationIds;

  ListBuilder<ScenarioPart>? _parts;
  ListBuilder<ScenarioPart> get parts =>
      _$this._parts ??= ListBuilder<ScenarioPart>();
  set parts(ListBuilder<ScenarioPart>? parts) => _$this._parts = parts;

  FeatureMatchBuilder() {
    FeatureMatch._defaults(this);
  }

  FeatureMatchBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _status = $v.status;
      _required_ = $v.required_;
      _value = $v.value;
      _details = $v.details?.toBuilder();
      _unit = $v.unit;
      _confidence = $v.confidence;
      _unitId = $v.unitId;
      _unitLabel = $v.unitLabel;
      _observationIds = $v.observationIds.toBuilder();
      _parts = $v.parts?.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureMatch other) {
    _$v = other as _$FeatureMatch;
  }

  @override
  void update(void Function(FeatureMatchBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureMatch build() => _build();

  _$FeatureMatch _build() {
    _$FeatureMatch _$result;
    try {
      _$result = _$v ??
          _$FeatureMatch._(
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'FeatureMatch', 'featureCode'),
            title: BuiltValueNullFieldError.checkNotNull(
                title, r'FeatureMatch', 'title'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'FeatureMatch', 'status'),
            required_: required_,
            value: value,
            details: _details?.build(),
            unit: unit,
            confidence: BuiltValueNullFieldError.checkNotNull(
                confidence, r'FeatureMatch', 'confidence'),
            unitId: unitId,
            unitLabel: unitLabel,
            observationIds: observationIds.build(),
            parts: _parts?.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'details';
        _details?.build();

        _$failedField = 'observationIds';
        observationIds.build();
        _$failedField = 'parts';
        _parts?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureMatch', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
