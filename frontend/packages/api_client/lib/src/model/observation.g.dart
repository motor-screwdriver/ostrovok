// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'observation.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const ObservationMethodEnum _$observationMethodEnum_geoCompute =
    const ObservationMethodEnum._('geoCompute');
const ObservationMethodEnum _$observationMethodEnum_officialDataset =
    const ObservationMethodEnum._('officialDataset');
const ObservationMethodEnum _$observationMethodEnum_osmTag =
    const ObservationMethodEnum._('osmTag');
const ObservationMethodEnum _$observationMethodEnum_textExtract =
    const ObservationMethodEnum._('textExtract');
const ObservationMethodEnum _$observationMethodEnum_hotelier =
    const ObservationMethodEnum._('hotelier');
const ObservationMethodEnum _$observationMethodEnum_composite =
    const ObservationMethodEnum._('composite');

ObservationMethodEnum _$observationMethodEnumValueOf(String name) {
  switch (name) {
    case 'geoCompute':
      return _$observationMethodEnum_geoCompute;
    case 'officialDataset':
      return _$observationMethodEnum_officialDataset;
    case 'osmTag':
      return _$observationMethodEnum_osmTag;
    case 'textExtract':
      return _$observationMethodEnum_textExtract;
    case 'hotelier':
      return _$observationMethodEnum_hotelier;
    case 'composite':
      return _$observationMethodEnum_composite;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<ObservationMethodEnum> _$observationMethodEnumValues =
    BuiltSet<ObservationMethodEnum>(const <ObservationMethodEnum>[
  _$observationMethodEnum_geoCompute,
  _$observationMethodEnum_officialDataset,
  _$observationMethodEnum_osmTag,
  _$observationMethodEnum_textExtract,
  _$observationMethodEnum_hotelier,
  _$observationMethodEnum_composite,
]);

Serializer<ObservationMethodEnum> _$observationMethodEnumSerializer =
    _$ObservationMethodEnumSerializer();

class _$ObservationMethodEnumSerializer
    implements PrimitiveSerializer<ObservationMethodEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'geoCompute': 'geo_compute',
    'officialDataset': 'official_dataset',
    'osmTag': 'osm_tag',
    'textExtract': 'text_extract',
    'hotelier': 'hotelier',
    'composite': 'composite',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'geo_compute': 'geoCompute',
    'official_dataset': 'officialDataset',
    'osm_tag': 'osmTag',
    'text_extract': 'textExtract',
    'hotelier': 'hotelier',
    'composite': 'composite',
  };

  @override
  final Iterable<Type> types = const <Type>[ObservationMethodEnum];
  @override
  final String wireName = 'ObservationMethodEnum';

  @override
  Object serialize(Serializers serializers, ObservationMethodEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  ObservationMethodEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      ObservationMethodEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Observation extends Observation {
  @override
  final String id;
  @override
  final String unitId;
  @override
  final String featureCode;
  @override
  final JsonObject? value;
  @override
  final BuiltMap<String, JsonObject?>? details;
  @override
  final String source_;
  @override
  final String sourceVersion;
  @override
  final ObservationMethodEnum method;
  @override
  final num confidence;
  @override
  final JsonObject evidence;
  @override
  final DateTime observedAt;

  factory _$Observation([void Function(ObservationBuilder)? updates]) =>
      (ObservationBuilder()..update(updates))._build();

  _$Observation._(
      {required this.id,
      required this.unitId,
      required this.featureCode,
      this.value,
      this.details,
      required this.source_,
      required this.sourceVersion,
      required this.method,
      required this.confidence,
      required this.evidence,
      required this.observedAt})
      : super._();
  @override
  Observation rebuild(void Function(ObservationBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ObservationBuilder toBuilder() => ObservationBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Observation &&
        id == other.id &&
        unitId == other.unitId &&
        featureCode == other.featureCode &&
        value == other.value &&
        details == other.details &&
        source_ == other.source_ &&
        sourceVersion == other.sourceVersion &&
        method == other.method &&
        confidence == other.confidence &&
        evidence == other.evidence &&
        observedAt == other.observedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, details.hashCode);
    _$hash = $jc(_$hash, source_.hashCode);
    _$hash = $jc(_$hash, sourceVersion.hashCode);
    _$hash = $jc(_$hash, method.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, evidence.hashCode);
    _$hash = $jc(_$hash, observedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Observation')
          ..add('id', id)
          ..add('unitId', unitId)
          ..add('featureCode', featureCode)
          ..add('value', value)
          ..add('details', details)
          ..add('source_', source_)
          ..add('sourceVersion', sourceVersion)
          ..add('method', method)
          ..add('confidence', confidence)
          ..add('evidence', evidence)
          ..add('observedAt', observedAt))
        .toString();
  }
}

class ObservationBuilder implements Builder<Observation, ObservationBuilder> {
  _$Observation? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(String? unitId) => _$this._unitId = unitId;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  MapBuilder<String, JsonObject?>? _details;
  MapBuilder<String, JsonObject?> get details =>
      _$this._details ??= MapBuilder<String, JsonObject?>();
  set details(MapBuilder<String, JsonObject?>? details) =>
      _$this._details = details;

  String? _source_;
  String? get source_ => _$this._source_;
  set source_(String? source_) => _$this._source_ = source_;

  String? _sourceVersion;
  String? get sourceVersion => _$this._sourceVersion;
  set sourceVersion(String? sourceVersion) =>
      _$this._sourceVersion = sourceVersion;

  ObservationMethodEnum? _method;
  ObservationMethodEnum? get method => _$this._method;
  set method(ObservationMethodEnum? method) => _$this._method = method;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(num? confidence) => _$this._confidence = confidence;

  JsonObject? _evidence;
  JsonObject? get evidence => _$this._evidence;
  set evidence(JsonObject? evidence) => _$this._evidence = evidence;

  DateTime? _observedAt;
  DateTime? get observedAt => _$this._observedAt;
  set observedAt(DateTime? observedAt) => _$this._observedAt = observedAt;

  ObservationBuilder() {
    Observation._defaults(this);
  }

  ObservationBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _unitId = $v.unitId;
      _featureCode = $v.featureCode;
      _value = $v.value;
      _details = $v.details?.toBuilder();
      _source_ = $v.source_;
      _sourceVersion = $v.sourceVersion;
      _method = $v.method;
      _confidence = $v.confidence;
      _evidence = $v.evidence;
      _observedAt = $v.observedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Observation other) {
    _$v = other as _$Observation;
  }

  @override
  void update(void Function(ObservationBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Observation build() => _build();

  _$Observation _build() {
    _$Observation _$result;
    try {
      _$result = _$v ??
          _$Observation._(
            id: BuiltValueNullFieldError.checkNotNull(id, r'Observation', 'id'),
            unitId: BuiltValueNullFieldError.checkNotNull(
                unitId, r'Observation', 'unitId'),
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'Observation', 'featureCode'),
            value: value,
            details: _details?.build(),
            source_: BuiltValueNullFieldError.checkNotNull(
                source_, r'Observation', 'source_'),
            sourceVersion: BuiltValueNullFieldError.checkNotNull(
                sourceVersion, r'Observation', 'sourceVersion'),
            method: BuiltValueNullFieldError.checkNotNull(
                method, r'Observation', 'method'),
            confidence: BuiltValueNullFieldError.checkNotNull(
                confidence, r'Observation', 'confidence'),
            evidence: BuiltValueNullFieldError.checkNotNull(
                evidence, r'Observation', 'evidence'),
            observedAt: BuiltValueNullFieldError.checkNotNull(
                observedAt, r'Observation', 'observedAt'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'details';
        _details?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'Observation', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
