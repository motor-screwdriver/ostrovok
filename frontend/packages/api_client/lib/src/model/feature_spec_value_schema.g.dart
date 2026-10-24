// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_value_schema.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnum_boolean =
    const FeatureSpecValueSchemaTypeEnum._('boolean');
const FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnum_number =
    const FeatureSpecValueSchemaTypeEnum._('number');
const FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnum_integer =
    const FeatureSpecValueSchemaTypeEnum._('integer');
const FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnum_enum_ =
    const FeatureSpecValueSchemaTypeEnum._('enum_');
const FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnum_string =
    const FeatureSpecValueSchemaTypeEnum._('string');

FeatureSpecValueSchemaTypeEnum _$featureSpecValueSchemaTypeEnumValueOf(
    String name) {
  switch (name) {
    case 'boolean':
      return _$featureSpecValueSchemaTypeEnum_boolean;
    case 'number':
      return _$featureSpecValueSchemaTypeEnum_number;
    case 'integer':
      return _$featureSpecValueSchemaTypeEnum_integer;
    case 'enum_':
      return _$featureSpecValueSchemaTypeEnum_enum_;
    case 'string':
      return _$featureSpecValueSchemaTypeEnum_string;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecValueSchemaTypeEnum>
    _$featureSpecValueSchemaTypeEnumValues = BuiltSet<
        FeatureSpecValueSchemaTypeEnum>(const <FeatureSpecValueSchemaTypeEnum>[
  _$featureSpecValueSchemaTypeEnum_boolean,
  _$featureSpecValueSchemaTypeEnum_number,
  _$featureSpecValueSchemaTypeEnum_integer,
  _$featureSpecValueSchemaTypeEnum_enum_,
  _$featureSpecValueSchemaTypeEnum_string,
]);

Serializer<FeatureSpecValueSchemaTypeEnum>
    _$featureSpecValueSchemaTypeEnumSerializer =
    _$FeatureSpecValueSchemaTypeEnumSerializer();

class _$FeatureSpecValueSchemaTypeEnumSerializer
    implements PrimitiveSerializer<FeatureSpecValueSchemaTypeEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'boolean': 'boolean',
    'number': 'number',
    'integer': 'integer',
    'enum_': 'enum',
    'string': 'string',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'boolean': 'boolean',
    'number': 'number',
    'integer': 'integer',
    'enum': 'enum_',
    'string': 'string',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecValueSchemaTypeEnum];
  @override
  final String wireName = 'FeatureSpecValueSchemaTypeEnum';

  @override
  Object serialize(
          Serializers serializers, FeatureSpecValueSchemaTypeEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecValueSchemaTypeEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecValueSchemaTypeEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecValueSchema extends FeatureSpecValueSchema {
  @override
  final FeatureSpecValueSchemaTypeEnum type;
  @override
  final String? unit;
  @override
  final BuiltList<String>? enumValues;
  @override
  final num? tolerance;
  @override
  final bool? higherIsBetter;
  @override
  final BuiltMap<String, JsonObject?>? detailsSchema;

  factory _$FeatureSpecValueSchema(
          [void Function(FeatureSpecValueSchemaBuilder)? updates]) =>
      (FeatureSpecValueSchemaBuilder()..update(updates))._build();

  _$FeatureSpecValueSchema._(
      {required this.type,
      this.unit,
      this.enumValues,
      this.tolerance,
      this.higherIsBetter,
      this.detailsSchema})
      : super._();
  @override
  FeatureSpecValueSchema rebuild(
          void Function(FeatureSpecValueSchemaBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecValueSchemaBuilder toBuilder() =>
      FeatureSpecValueSchemaBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecValueSchema &&
        type == other.type &&
        unit == other.unit &&
        enumValues == other.enumValues &&
        tolerance == other.tolerance &&
        higherIsBetter == other.higherIsBetter &&
        detailsSchema == other.detailsSchema;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, type.hashCode);
    _$hash = $jc(_$hash, unit.hashCode);
    _$hash = $jc(_$hash, enumValues.hashCode);
    _$hash = $jc(_$hash, tolerance.hashCode);
    _$hash = $jc(_$hash, higherIsBetter.hashCode);
    _$hash = $jc(_$hash, detailsSchema.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecValueSchema')
          ..add('type', type)
          ..add('unit', unit)
          ..add('enumValues', enumValues)
          ..add('tolerance', tolerance)
          ..add('higherIsBetter', higherIsBetter)
          ..add('detailsSchema', detailsSchema))
        .toString();
  }
}

class FeatureSpecValueSchemaBuilder
    implements Builder<FeatureSpecValueSchema, FeatureSpecValueSchemaBuilder> {
  _$FeatureSpecValueSchema? _$v;

  FeatureSpecValueSchemaTypeEnum? _type;
  FeatureSpecValueSchemaTypeEnum? get type => _$this._type;
  set type(FeatureSpecValueSchemaTypeEnum? type) => _$this._type = type;

  String? _unit;
  String? get unit => _$this._unit;
  set unit(String? unit) => _$this._unit = unit;

  ListBuilder<String>? _enumValues;
  ListBuilder<String> get enumValues =>
      _$this._enumValues ??= ListBuilder<String>();
  set enumValues(ListBuilder<String>? enumValues) =>
      _$this._enumValues = enumValues;

  num? _tolerance;
  num? get tolerance => _$this._tolerance;
  set tolerance(num? tolerance) => _$this._tolerance = tolerance;

  bool? _higherIsBetter;
  bool? get higherIsBetter => _$this._higherIsBetter;
  set higherIsBetter(bool? higherIsBetter) =>
      _$this._higherIsBetter = higherIsBetter;

  MapBuilder<String, JsonObject?>? _detailsSchema;
  MapBuilder<String, JsonObject?> get detailsSchema =>
      _$this._detailsSchema ??= MapBuilder<String, JsonObject?>();
  set detailsSchema(MapBuilder<String, JsonObject?>? detailsSchema) =>
      _$this._detailsSchema = detailsSchema;

  FeatureSpecValueSchemaBuilder() {
    FeatureSpecValueSchema._defaults(this);
  }

  FeatureSpecValueSchemaBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _type = $v.type;
      _unit = $v.unit;
      _enumValues = $v.enumValues?.toBuilder();
      _tolerance = $v.tolerance;
      _higherIsBetter = $v.higherIsBetter;
      _detailsSchema = $v.detailsSchema?.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecValueSchema other) {
    _$v = other as _$FeatureSpecValueSchema;
  }

  @override
  void update(void Function(FeatureSpecValueSchemaBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecValueSchema build() => _build();

  _$FeatureSpecValueSchema _build() {
    _$FeatureSpecValueSchema _$result;
    try {
      _$result = _$v ??
          _$FeatureSpecValueSchema._(
            type: BuiltValueNullFieldError.checkNotNull(
                type, r'FeatureSpecValueSchema', 'type'),
            unit: unit,
            enumValues: _enumValues?.build(),
            tolerance: tolerance,
            higherIsBetter: higherIsBetter,
            detailsSchema: _detailsSchema?.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'enumValues';
        _enumValues?.build();

        _$failedField = 'detailsSchema';
        _detailsSchema?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpecValueSchema', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
