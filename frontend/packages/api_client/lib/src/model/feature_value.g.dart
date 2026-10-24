// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_value.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureValueStatusEnum _$featureValueStatusEnum_known =
    const FeatureValueStatusEnum._('known');
const FeatureValueStatusEnum _$featureValueStatusEnum_unknown =
    const FeatureValueStatusEnum._('unknown');
const FeatureValueStatusEnum _$featureValueStatusEnum_conflict =
    const FeatureValueStatusEnum._('conflict');
const FeatureValueStatusEnum _$featureValueStatusEnum_stale =
    const FeatureValueStatusEnum._('stale');

FeatureValueStatusEnum _$featureValueStatusEnumValueOf(String name) {
  switch (name) {
    case 'known':
      return _$featureValueStatusEnum_known;
    case 'unknown':
      return _$featureValueStatusEnum_unknown;
    case 'conflict':
      return _$featureValueStatusEnum_conflict;
    case 'stale':
      return _$featureValueStatusEnum_stale;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureValueStatusEnum> _$featureValueStatusEnumValues =
    BuiltSet<FeatureValueStatusEnum>(const <FeatureValueStatusEnum>[
  _$featureValueStatusEnum_known,
  _$featureValueStatusEnum_unknown,
  _$featureValueStatusEnum_conflict,
  _$featureValueStatusEnum_stale,
]);

Serializer<FeatureValueStatusEnum> _$featureValueStatusEnumSerializer =
    _$FeatureValueStatusEnumSerializer();

class _$FeatureValueStatusEnumSerializer
    implements PrimitiveSerializer<FeatureValueStatusEnum> {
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
  final Iterable<Type> types = const <Type>[FeatureValueStatusEnum];
  @override
  final String wireName = 'FeatureValueStatusEnum';

  @override
  Object serialize(Serializers serializers, FeatureValueStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureValueStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureValueStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

abstract class FeatureValueBuilder {
  void replace(FeatureValue other);
  void update(void Function(FeatureValueBuilder) updates);
  String? get unitId;
  set unitId(String? unitId);

  String? get featureCode;
  set featureCode(String? featureCode);

  JsonObject? get value;
  set value(JsonObject? value);

  MapBuilder<String, JsonObject?> get details;
  set details(MapBuilder<String, JsonObject?>? details);

  num? get confidence;
  set confidence(num? confidence);

  FeatureValueStatusEnum? get status;
  set status(FeatureValueStatusEnum? status);

  bool? get hasConflict;
  set hasConflict(bool? hasConflict);

  ConflictBuilder get conflict;
  set conflict(ConflictBuilder? conflict);

  ListBuilder<String> get observationIds;
  set observationIds(ListBuilder<String>? observationIds);

  DateTime? get nextCheckAt;
  set nextCheckAt(DateTime? nextCheckAt);

  int? get version;
  set version(int? version);

  DateTime? get updatedAt;
  set updatedAt(DateTime? updatedAt);
}

class _$$FeatureValue extends $FeatureValue {
  @override
  final String unitId;
  @override
  final String featureCode;
  @override
  final JsonObject? value;
  @override
  final BuiltMap<String, JsonObject?>? details;
  @override
  final num confidence;
  @override
  final FeatureValueStatusEnum status;
  @override
  final bool hasConflict;
  @override
  final Conflict? conflict;
  @override
  final BuiltList<String> observationIds;
  @override
  final DateTime? nextCheckAt;
  @override
  final int version;
  @override
  final DateTime? updatedAt;

  factory _$$FeatureValue([void Function($FeatureValueBuilder)? updates]) =>
      ($FeatureValueBuilder()..update(updates))._build();

  _$$FeatureValue._(
      {required this.unitId,
      required this.featureCode,
      this.value,
      this.details,
      required this.confidence,
      required this.status,
      required this.hasConflict,
      this.conflict,
      required this.observationIds,
      this.nextCheckAt,
      required this.version,
      this.updatedAt})
      : super._();
  @override
  $FeatureValue rebuild(void Function($FeatureValueBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  $FeatureValueBuilder toBuilder() => $FeatureValueBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is $FeatureValue &&
        unitId == other.unitId &&
        featureCode == other.featureCode &&
        value == other.value &&
        details == other.details &&
        confidence == other.confidence &&
        status == other.status &&
        hasConflict == other.hasConflict &&
        conflict == other.conflict &&
        observationIds == other.observationIds &&
        nextCheckAt == other.nextCheckAt &&
        version == other.version &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, details.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, hasConflict.hashCode);
    _$hash = $jc(_$hash, conflict.hashCode);
    _$hash = $jc(_$hash, observationIds.hashCode);
    _$hash = $jc(_$hash, nextCheckAt.hashCode);
    _$hash = $jc(_$hash, version.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'$FeatureValue')
          ..add('unitId', unitId)
          ..add('featureCode', featureCode)
          ..add('value', value)
          ..add('details', details)
          ..add('confidence', confidence)
          ..add('status', status)
          ..add('hasConflict', hasConflict)
          ..add('conflict', conflict)
          ..add('observationIds', observationIds)
          ..add('nextCheckAt', nextCheckAt)
          ..add('version', version)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class $FeatureValueBuilder
    implements
        Builder<$FeatureValue, $FeatureValueBuilder>,
        FeatureValueBuilder {
  _$$FeatureValue? _$v;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(covariant String? unitId) => _$this._unitId = unitId;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(covariant String? featureCode) =>
      _$this._featureCode = featureCode;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(covariant JsonObject? value) => _$this._value = value;

  MapBuilder<String, JsonObject?>? _details;
  MapBuilder<String, JsonObject?> get details =>
      _$this._details ??= MapBuilder<String, JsonObject?>();
  set details(covariant MapBuilder<String, JsonObject?>? details) =>
      _$this._details = details;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(covariant num? confidence) => _$this._confidence = confidence;

  FeatureValueStatusEnum? _status;
  FeatureValueStatusEnum? get status => _$this._status;
  set status(covariant FeatureValueStatusEnum? status) =>
      _$this._status = status;

  bool? _hasConflict;
  bool? get hasConflict => _$this._hasConflict;
  set hasConflict(covariant bool? hasConflict) =>
      _$this._hasConflict = hasConflict;

  ConflictBuilder? _conflict;
  ConflictBuilder get conflict => _$this._conflict ??= ConflictBuilder();
  set conflict(covariant ConflictBuilder? conflict) =>
      _$this._conflict = conflict;

  ListBuilder<String>? _observationIds;
  ListBuilder<String> get observationIds =>
      _$this._observationIds ??= ListBuilder<String>();
  set observationIds(covariant ListBuilder<String>? observationIds) =>
      _$this._observationIds = observationIds;

  DateTime? _nextCheckAt;
  DateTime? get nextCheckAt => _$this._nextCheckAt;
  set nextCheckAt(covariant DateTime? nextCheckAt) =>
      _$this._nextCheckAt = nextCheckAt;

  int? _version;
  int? get version => _$this._version;
  set version(covariant int? version) => _$this._version = version;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(covariant DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  $FeatureValueBuilder() {
    $FeatureValue._defaults(this);
  }

  $FeatureValueBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _unitId = $v.unitId;
      _featureCode = $v.featureCode;
      _value = $v.value;
      _details = $v.details?.toBuilder();
      _confidence = $v.confidence;
      _status = $v.status;
      _hasConflict = $v.hasConflict;
      _conflict = $v.conflict?.toBuilder();
      _observationIds = $v.observationIds.toBuilder();
      _nextCheckAt = $v.nextCheckAt;
      _version = $v.version;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(covariant $FeatureValue other) {
    _$v = other as _$$FeatureValue;
  }

  @override
  void update(void Function($FeatureValueBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  $FeatureValue build() => _build();

  _$$FeatureValue _build() {
    _$$FeatureValue _$result;
    try {
      _$result = _$v ??
          _$$FeatureValue._(
            unitId: BuiltValueNullFieldError.checkNotNull(
                unitId, r'$FeatureValue', 'unitId'),
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'$FeatureValue', 'featureCode'),
            value: value,
            details: _details?.build(),
            confidence: BuiltValueNullFieldError.checkNotNull(
                confidence, r'$FeatureValue', 'confidence'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'$FeatureValue', 'status'),
            hasConflict: BuiltValueNullFieldError.checkNotNull(
                hasConflict, r'$FeatureValue', 'hasConflict'),
            conflict: _conflict?.build(),
            observationIds: observationIds.build(),
            nextCheckAt: nextCheckAt,
            version: BuiltValueNullFieldError.checkNotNull(
                version, r'$FeatureValue', 'version'),
            updatedAt: updatedAt,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'details';
        _details?.build();

        _$failedField = 'conflict';
        _conflict?.build();
        _$failedField = 'observationIds';
        observationIds.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'$FeatureValue', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
