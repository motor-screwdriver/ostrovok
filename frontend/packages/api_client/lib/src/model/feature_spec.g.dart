// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureSpecGroupEnum _$featureSpecGroupEnum_viewLight =
    const FeatureSpecGroupEnum._('viewLight');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_noise =
    const FeatureSpecGroupEnum._('noise');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_access =
    const FeatureSpecGroupEnum._('access');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_nightFamily =
    const FeatureSpecGroupEnum._('nightFamily');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_environment =
    const FeatureSpecGroupEnum._('environment');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_connectivity =
    const FeatureSpecGroupEnum._('connectivity');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_building =
    const FeatureSpecGroupEnum._('building');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_hotelier =
    const FeatureSpecGroupEnum._('hotelier');
const FeatureSpecGroupEnum _$featureSpecGroupEnum_composite =
    const FeatureSpecGroupEnum._('composite');

FeatureSpecGroupEnum _$featureSpecGroupEnumValueOf(String name) {
  switch (name) {
    case 'viewLight':
      return _$featureSpecGroupEnum_viewLight;
    case 'noise':
      return _$featureSpecGroupEnum_noise;
    case 'access':
      return _$featureSpecGroupEnum_access;
    case 'nightFamily':
      return _$featureSpecGroupEnum_nightFamily;
    case 'environment':
      return _$featureSpecGroupEnum_environment;
    case 'connectivity':
      return _$featureSpecGroupEnum_connectivity;
    case 'building':
      return _$featureSpecGroupEnum_building;
    case 'hotelier':
      return _$featureSpecGroupEnum_hotelier;
    case 'composite':
      return _$featureSpecGroupEnum_composite;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecGroupEnum> _$featureSpecGroupEnumValues =
    BuiltSet<FeatureSpecGroupEnum>(const <FeatureSpecGroupEnum>[
  _$featureSpecGroupEnum_viewLight,
  _$featureSpecGroupEnum_noise,
  _$featureSpecGroupEnum_access,
  _$featureSpecGroupEnum_nightFamily,
  _$featureSpecGroupEnum_environment,
  _$featureSpecGroupEnum_connectivity,
  _$featureSpecGroupEnum_building,
  _$featureSpecGroupEnum_hotelier,
  _$featureSpecGroupEnum_composite,
]);

const FeatureSpecLevelEnum _$featureSpecLevelEnum_region =
    const FeatureSpecLevelEnum._('region');
const FeatureSpecLevelEnum _$featureSpecLevelEnum_area =
    const FeatureSpecLevelEnum._('area');
const FeatureSpecLevelEnum _$featureSpecLevelEnum_hotel =
    const FeatureSpecLevelEnum._('hotel');
const FeatureSpecLevelEnum _$featureSpecLevelEnum_facade =
    const FeatureSpecLevelEnum._('facade');
const FeatureSpecLevelEnum _$featureSpecLevelEnum_floorBand =
    const FeatureSpecLevelEnum._('floorBand');
const FeatureSpecLevelEnum _$featureSpecLevelEnum_room =
    const FeatureSpecLevelEnum._('room');

FeatureSpecLevelEnum _$featureSpecLevelEnumValueOf(String name) {
  switch (name) {
    case 'region':
      return _$featureSpecLevelEnum_region;
    case 'area':
      return _$featureSpecLevelEnum_area;
    case 'hotel':
      return _$featureSpecLevelEnum_hotel;
    case 'facade':
      return _$featureSpecLevelEnum_facade;
    case 'floorBand':
      return _$featureSpecLevelEnum_floorBand;
    case 'room':
      return _$featureSpecLevelEnum_room;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecLevelEnum> _$featureSpecLevelEnumValues =
    BuiltSet<FeatureSpecLevelEnum>(const <FeatureSpecLevelEnum>[
  _$featureSpecLevelEnum_region,
  _$featureSpecLevelEnum_area,
  _$featureSpecLevelEnum_hotel,
  _$featureSpecLevelEnum_facade,
  _$featureSpecLevelEnum_floorBand,
  _$featureSpecLevelEnum_room,
]);

const FeatureSpecStatusEnum _$featureSpecStatusEnum_stable =
    const FeatureSpecStatusEnum._('stable');
const FeatureSpecStatusEnum _$featureSpecStatusEnum_experimental =
    const FeatureSpecStatusEnum._('experimental');

FeatureSpecStatusEnum _$featureSpecStatusEnumValueOf(String name) {
  switch (name) {
    case 'stable':
      return _$featureSpecStatusEnum_stable;
    case 'experimental':
      return _$featureSpecStatusEnum_experimental;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecStatusEnum> _$featureSpecStatusEnumValues =
    BuiltSet<FeatureSpecStatusEnum>(const <FeatureSpecStatusEnum>[
  _$featureSpecStatusEnum_stable,
  _$featureSpecStatusEnum_experimental,
]);

const FeatureSpecCreatedByEnum _$featureSpecCreatedByEnum_seed =
    const FeatureSpecCreatedByEnum._('seed');
const FeatureSpecCreatedByEnum _$featureSpecCreatedByEnum_agent =
    const FeatureSpecCreatedByEnum._('agent');
const FeatureSpecCreatedByEnum _$featureSpecCreatedByEnum_human =
    const FeatureSpecCreatedByEnum._('human');

FeatureSpecCreatedByEnum _$featureSpecCreatedByEnumValueOf(String name) {
  switch (name) {
    case 'seed':
      return _$featureSpecCreatedByEnum_seed;
    case 'agent':
      return _$featureSpecCreatedByEnum_agent;
    case 'human':
      return _$featureSpecCreatedByEnum_human;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecCreatedByEnum> _$featureSpecCreatedByEnumValues =
    BuiltSet<FeatureSpecCreatedByEnum>(const <FeatureSpecCreatedByEnum>[
  _$featureSpecCreatedByEnum_seed,
  _$featureSpecCreatedByEnum_agent,
  _$featureSpecCreatedByEnum_human,
]);

Serializer<FeatureSpecGroupEnum> _$featureSpecGroupEnumSerializer =
    _$FeatureSpecGroupEnumSerializer();
Serializer<FeatureSpecLevelEnum> _$featureSpecLevelEnumSerializer =
    _$FeatureSpecLevelEnumSerializer();
Serializer<FeatureSpecStatusEnum> _$featureSpecStatusEnumSerializer =
    _$FeatureSpecStatusEnumSerializer();
Serializer<FeatureSpecCreatedByEnum> _$featureSpecCreatedByEnumSerializer =
    _$FeatureSpecCreatedByEnumSerializer();

class _$FeatureSpecGroupEnumSerializer
    implements PrimitiveSerializer<FeatureSpecGroupEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'viewLight': 'view_light',
    'noise': 'noise',
    'access': 'access',
    'nightFamily': 'night_family',
    'environment': 'environment',
    'connectivity': 'connectivity',
    'building': 'building',
    'hotelier': 'hotelier',
    'composite': 'composite',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'view_light': 'viewLight',
    'noise': 'noise',
    'access': 'access',
    'night_family': 'nightFamily',
    'environment': 'environment',
    'connectivity': 'connectivity',
    'building': 'building',
    'hotelier': 'hotelier',
    'composite': 'composite',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecGroupEnum];
  @override
  final String wireName = 'FeatureSpecGroupEnum';

  @override
  Object serialize(Serializers serializers, FeatureSpecGroupEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecGroupEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecGroupEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecLevelEnumSerializer
    implements PrimitiveSerializer<FeatureSpecLevelEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'region': 'region',
    'area': 'area',
    'hotel': 'hotel',
    'facade': 'facade',
    'floorBand': 'floor_band',
    'room': 'room',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'region': 'region',
    'area': 'area',
    'hotel': 'hotel',
    'facade': 'facade',
    'floor_band': 'floorBand',
    'room': 'room',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecLevelEnum];
  @override
  final String wireName = 'FeatureSpecLevelEnum';

  @override
  Object serialize(Serializers serializers, FeatureSpecLevelEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecLevelEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecLevelEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecStatusEnumSerializer
    implements PrimitiveSerializer<FeatureSpecStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'stable': 'stable',
    'experimental': 'experimental',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'stable': 'stable',
    'experimental': 'experimental',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecStatusEnum];
  @override
  final String wireName = 'FeatureSpecStatusEnum';

  @override
  Object serialize(Serializers serializers, FeatureSpecStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecCreatedByEnumSerializer
    implements PrimitiveSerializer<FeatureSpecCreatedByEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'seed': 'seed',
    'agent': 'agent',
    'human': 'human',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'seed': 'seed',
    'agent': 'agent',
    'human': 'human',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecCreatedByEnum];
  @override
  final String wireName = 'FeatureSpecCreatedByEnum';

  @override
  Object serialize(Serializers serializers, FeatureSpecCreatedByEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecCreatedByEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecCreatedByEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpec extends FeatureSpec {
  @override
  final String code;
  @override
  final String titleRu;
  @override
  final String descriptionRu;
  @override
  final FeatureSpecGroupEnum group;
  @override
  final FeatureSpecValueSchema valueSchema;
  @override
  final FeatureSpecLevelEnum level;
  @override
  final int ttlDays;
  @override
  final BuiltList<FeatureSpecToolHintsInner>? toolHints;
  @override
  final FeatureSpecAskHotelier? askHotelier;
  @override
  final BuiltList<String>? compositeOf;
  @override
  final FeatureSpecQuery? query;
  @override
  final bool? attention;
  @override
  final FeatureSpecStatusEnum? status;
  @override
  final FeatureSpecCreatedByEnum? createdBy;
  @override
  final int? version;

  factory _$FeatureSpec([void Function(FeatureSpecBuilder)? updates]) =>
      (FeatureSpecBuilder()..update(updates))._build();

  _$FeatureSpec._(
      {required this.code,
      required this.titleRu,
      required this.descriptionRu,
      required this.group,
      required this.valueSchema,
      required this.level,
      required this.ttlDays,
      this.toolHints,
      this.askHotelier,
      this.compositeOf,
      this.query,
      this.attention,
      this.status,
      this.createdBy,
      this.version})
      : super._();
  @override
  FeatureSpec rebuild(void Function(FeatureSpecBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecBuilder toBuilder() => FeatureSpecBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpec &&
        code == other.code &&
        titleRu == other.titleRu &&
        descriptionRu == other.descriptionRu &&
        group == other.group &&
        valueSchema == other.valueSchema &&
        level == other.level &&
        ttlDays == other.ttlDays &&
        toolHints == other.toolHints &&
        askHotelier == other.askHotelier &&
        compositeOf == other.compositeOf &&
        query == other.query &&
        attention == other.attention &&
        status == other.status &&
        createdBy == other.createdBy &&
        version == other.version;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, code.hashCode);
    _$hash = $jc(_$hash, titleRu.hashCode);
    _$hash = $jc(_$hash, descriptionRu.hashCode);
    _$hash = $jc(_$hash, group.hashCode);
    _$hash = $jc(_$hash, valueSchema.hashCode);
    _$hash = $jc(_$hash, level.hashCode);
    _$hash = $jc(_$hash, ttlDays.hashCode);
    _$hash = $jc(_$hash, toolHints.hashCode);
    _$hash = $jc(_$hash, askHotelier.hashCode);
    _$hash = $jc(_$hash, compositeOf.hashCode);
    _$hash = $jc(_$hash, query.hashCode);
    _$hash = $jc(_$hash, attention.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, version.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpec')
          ..add('code', code)
          ..add('titleRu', titleRu)
          ..add('descriptionRu', descriptionRu)
          ..add('group', group)
          ..add('valueSchema', valueSchema)
          ..add('level', level)
          ..add('ttlDays', ttlDays)
          ..add('toolHints', toolHints)
          ..add('askHotelier', askHotelier)
          ..add('compositeOf', compositeOf)
          ..add('query', query)
          ..add('attention', attention)
          ..add('status', status)
          ..add('createdBy', createdBy)
          ..add('version', version))
        .toString();
  }
}

class FeatureSpecBuilder implements Builder<FeatureSpec, FeatureSpecBuilder> {
  _$FeatureSpec? _$v;

  String? _code;
  String? get code => _$this._code;
  set code(String? code) => _$this._code = code;

  String? _titleRu;
  String? get titleRu => _$this._titleRu;
  set titleRu(String? titleRu) => _$this._titleRu = titleRu;

  String? _descriptionRu;
  String? get descriptionRu => _$this._descriptionRu;
  set descriptionRu(String? descriptionRu) =>
      _$this._descriptionRu = descriptionRu;

  FeatureSpecGroupEnum? _group;
  FeatureSpecGroupEnum? get group => _$this._group;
  set group(FeatureSpecGroupEnum? group) => _$this._group = group;

  FeatureSpecValueSchemaBuilder? _valueSchema;
  FeatureSpecValueSchemaBuilder get valueSchema =>
      _$this._valueSchema ??= FeatureSpecValueSchemaBuilder();
  set valueSchema(FeatureSpecValueSchemaBuilder? valueSchema) =>
      _$this._valueSchema = valueSchema;

  FeatureSpecLevelEnum? _level;
  FeatureSpecLevelEnum? get level => _$this._level;
  set level(FeatureSpecLevelEnum? level) => _$this._level = level;

  int? _ttlDays;
  int? get ttlDays => _$this._ttlDays;
  set ttlDays(int? ttlDays) => _$this._ttlDays = ttlDays;

  ListBuilder<FeatureSpecToolHintsInner>? _toolHints;
  ListBuilder<FeatureSpecToolHintsInner> get toolHints =>
      _$this._toolHints ??= ListBuilder<FeatureSpecToolHintsInner>();
  set toolHints(ListBuilder<FeatureSpecToolHintsInner>? toolHints) =>
      _$this._toolHints = toolHints;

  FeatureSpecAskHotelierBuilder? _askHotelier;
  FeatureSpecAskHotelierBuilder get askHotelier =>
      _$this._askHotelier ??= FeatureSpecAskHotelierBuilder();
  set askHotelier(FeatureSpecAskHotelierBuilder? askHotelier) =>
      _$this._askHotelier = askHotelier;

  ListBuilder<String>? _compositeOf;
  ListBuilder<String> get compositeOf =>
      _$this._compositeOf ??= ListBuilder<String>();
  set compositeOf(ListBuilder<String>? compositeOf) =>
      _$this._compositeOf = compositeOf;

  FeatureSpecQueryBuilder? _query;
  FeatureSpecQueryBuilder get query =>
      _$this._query ??= FeatureSpecQueryBuilder();
  set query(FeatureSpecQueryBuilder? query) => _$this._query = query;

  bool? _attention;
  bool? get attention => _$this._attention;
  set attention(bool? attention) => _$this._attention = attention;

  FeatureSpecStatusEnum? _status;
  FeatureSpecStatusEnum? get status => _$this._status;
  set status(FeatureSpecStatusEnum? status) => _$this._status = status;

  FeatureSpecCreatedByEnum? _createdBy;
  FeatureSpecCreatedByEnum? get createdBy => _$this._createdBy;
  set createdBy(FeatureSpecCreatedByEnum? createdBy) =>
      _$this._createdBy = createdBy;

  int? _version;
  int? get version => _$this._version;
  set version(int? version) => _$this._version = version;

  FeatureSpecBuilder() {
    FeatureSpec._defaults(this);
  }

  FeatureSpecBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _code = $v.code;
      _titleRu = $v.titleRu;
      _descriptionRu = $v.descriptionRu;
      _group = $v.group;
      _valueSchema = $v.valueSchema.toBuilder();
      _level = $v.level;
      _ttlDays = $v.ttlDays;
      _toolHints = $v.toolHints?.toBuilder();
      _askHotelier = $v.askHotelier?.toBuilder();
      _compositeOf = $v.compositeOf?.toBuilder();
      _query = $v.query?.toBuilder();
      _attention = $v.attention;
      _status = $v.status;
      _createdBy = $v.createdBy;
      _version = $v.version;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpec other) {
    _$v = other as _$FeatureSpec;
  }

  @override
  void update(void Function(FeatureSpecBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpec build() => _build();

  _$FeatureSpec _build() {
    _$FeatureSpec _$result;
    try {
      _$result = _$v ??
          _$FeatureSpec._(
            code: BuiltValueNullFieldError.checkNotNull(
                code, r'FeatureSpec', 'code'),
            titleRu: BuiltValueNullFieldError.checkNotNull(
                titleRu, r'FeatureSpec', 'titleRu'),
            descriptionRu: BuiltValueNullFieldError.checkNotNull(
                descriptionRu, r'FeatureSpec', 'descriptionRu'),
            group: BuiltValueNullFieldError.checkNotNull(
                group, r'FeatureSpec', 'group'),
            valueSchema: valueSchema.build(),
            level: BuiltValueNullFieldError.checkNotNull(
                level, r'FeatureSpec', 'level'),
            ttlDays: BuiltValueNullFieldError.checkNotNull(
                ttlDays, r'FeatureSpec', 'ttlDays'),
            toolHints: _toolHints?.build(),
            askHotelier: _askHotelier?.build(),
            compositeOf: _compositeOf?.build(),
            query: _query?.build(),
            attention: attention,
            status: status,
            createdBy: createdBy,
            version: version,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'valueSchema';
        valueSchema.build();

        _$failedField = 'toolHints';
        _toolHints?.build();
        _$failedField = 'askHotelier';
        _askHotelier?.build();
        _$failedField = 'compositeOf';
        _compositeOf?.build();
        _$failedField = 'query';
        _query?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpec', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
