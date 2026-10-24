// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_value_view.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureValueViewStatusEnum _$featureValueViewStatusEnum_known =
    const FeatureValueViewStatusEnum._('known');
const FeatureValueViewStatusEnum _$featureValueViewStatusEnum_unknown =
    const FeatureValueViewStatusEnum._('unknown');
const FeatureValueViewStatusEnum _$featureValueViewStatusEnum_conflict =
    const FeatureValueViewStatusEnum._('conflict');
const FeatureValueViewStatusEnum _$featureValueViewStatusEnum_stale =
    const FeatureValueViewStatusEnum._('stale');

FeatureValueViewStatusEnum _$featureValueViewStatusEnumValueOf(String name) {
  switch (name) {
    case 'known':
      return _$featureValueViewStatusEnum_known;
    case 'unknown':
      return _$featureValueViewStatusEnum_unknown;
    case 'conflict':
      return _$featureValueViewStatusEnum_conflict;
    case 'stale':
      return _$featureValueViewStatusEnum_stale;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureValueViewStatusEnum> _$featureValueViewStatusEnumValues =
    BuiltSet<FeatureValueViewStatusEnum>(const <FeatureValueViewStatusEnum>[
  _$featureValueViewStatusEnum_known,
  _$featureValueViewStatusEnum_unknown,
  _$featureValueViewStatusEnum_conflict,
  _$featureValueViewStatusEnum_stale,
]);

Serializer<FeatureValueViewStatusEnum> _$featureValueViewStatusEnumSerializer =
    _$FeatureValueViewStatusEnumSerializer();

class _$FeatureValueViewStatusEnumSerializer
    implements PrimitiveSerializer<FeatureValueViewStatusEnum> {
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
  final Iterable<Type> types = const <Type>[FeatureValueViewStatusEnum];
  @override
  final String wireName = 'FeatureValueViewStatusEnum';

  @override
  Object serialize(Serializers serializers, FeatureValueViewStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureValueViewStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureValueViewStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureValueView extends FeatureValueView {
  @override
  final String level;
  @override
  final String unitLabel;
  @override
  final BuiltList<Observation> observations;
  @override
  final String? valueUnit;
  @override
  final String title;
  @override
  final bool? higherIsBetter;
  @override
  final String group;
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

  factory _$FeatureValueView(
          [void Function(FeatureValueViewBuilder)? updates]) =>
      (FeatureValueViewBuilder()..update(updates))._build();

  _$FeatureValueView._(
      {required this.level,
      required this.unitLabel,
      required this.observations,
      this.valueUnit,
      required this.title,
      this.higherIsBetter,
      required this.group,
      required this.unitId,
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
  FeatureValueView rebuild(void Function(FeatureValueViewBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureValueViewBuilder toBuilder() =>
      FeatureValueViewBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureValueView &&
        level == other.level &&
        unitLabel == other.unitLabel &&
        observations == other.observations &&
        valueUnit == other.valueUnit &&
        title == other.title &&
        higherIsBetter == other.higherIsBetter &&
        group == other.group &&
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
    _$hash = $jc(_$hash, level.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jc(_$hash, observations.hashCode);
    _$hash = $jc(_$hash, valueUnit.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, higherIsBetter.hashCode);
    _$hash = $jc(_$hash, group.hashCode);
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
    return (newBuiltValueToStringHelper(r'FeatureValueView')
          ..add('level', level)
          ..add('unitLabel', unitLabel)
          ..add('observations', observations)
          ..add('valueUnit', valueUnit)
          ..add('title', title)
          ..add('higherIsBetter', higherIsBetter)
          ..add('group', group)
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

class FeatureValueViewBuilder
    implements
        Builder<FeatureValueView, FeatureValueViewBuilder>,
        FeatureValueBuilder {
  _$FeatureValueView? _$v;

  String? _level;
  String? get level => _$this._level;
  set level(covariant String? level) => _$this._level = level;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(covariant String? unitLabel) => _$this._unitLabel = unitLabel;

  ListBuilder<Observation>? _observations;
  ListBuilder<Observation> get observations =>
      _$this._observations ??= ListBuilder<Observation>();
  set observations(covariant ListBuilder<Observation>? observations) =>
      _$this._observations = observations;

  String? _valueUnit;
  String? get valueUnit => _$this._valueUnit;
  set valueUnit(covariant String? valueUnit) => _$this._valueUnit = valueUnit;

  String? _title;
  String? get title => _$this._title;
  set title(covariant String? title) => _$this._title = title;

  bool? _higherIsBetter;
  bool? get higherIsBetter => _$this._higherIsBetter;
  set higherIsBetter(covariant bool? higherIsBetter) =>
      _$this._higherIsBetter = higherIsBetter;

  String? _group;
  String? get group => _$this._group;
  set group(covariant String? group) => _$this._group = group;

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

  FeatureValueViewBuilder() {
    FeatureValueView._defaults(this);
  }

  FeatureValueViewBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _level = $v.level;
      _unitLabel = $v.unitLabel;
      _observations = $v.observations.toBuilder();
      _valueUnit = $v.valueUnit;
      _title = $v.title;
      _higherIsBetter = $v.higherIsBetter;
      _group = $v.group;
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
  void replace(covariant FeatureValueView other) {
    _$v = other as _$FeatureValueView;
  }

  @override
  void update(void Function(FeatureValueViewBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureValueView build() => _build();

  _$FeatureValueView _build() {
    _$FeatureValueView _$result;
    try {
      _$result = _$v ??
          _$FeatureValueView._(
            level: BuiltValueNullFieldError.checkNotNull(
                level, r'FeatureValueView', 'level'),
            unitLabel: BuiltValueNullFieldError.checkNotNull(
                unitLabel, r'FeatureValueView', 'unitLabel'),
            observations: observations.build(),
            valueUnit: valueUnit,
            title: BuiltValueNullFieldError.checkNotNull(
                title, r'FeatureValueView', 'title'),
            higherIsBetter: higherIsBetter,
            group: BuiltValueNullFieldError.checkNotNull(
                group, r'FeatureValueView', 'group'),
            unitId: BuiltValueNullFieldError.checkNotNull(
                unitId, r'FeatureValueView', 'unitId'),
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'FeatureValueView', 'featureCode'),
            value: value,
            details: _details?.build(),
            confidence: BuiltValueNullFieldError.checkNotNull(
                confidence, r'FeatureValueView', 'confidence'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'FeatureValueView', 'status'),
            hasConflict: BuiltValueNullFieldError.checkNotNull(
                hasConflict, r'FeatureValueView', 'hasConflict'),
            conflict: _conflict?.build(),
            observationIds: observationIds.build(),
            nextCheckAt: nextCheckAt,
            version: BuiltValueNullFieldError.checkNotNull(
                version, r'FeatureValueView', 'version'),
            updatedAt: updatedAt,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'observations';
        observations.build();

        _$failedField = 'details';
        _details?.build();

        _$failedField = 'conflict';
        _conflict?.build();
        _$failedField = 'observationIds';
        observationIds.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureValueView', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
