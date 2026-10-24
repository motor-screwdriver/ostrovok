//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec_value_schema.g.dart';

/// FeatureSpecValueSchema
///
/// Properties:
/// * [type] 
/// * [unit] - Единицы: m, min, dB, µg/m3, °C, floors, ...
/// * [enumValues] 
/// * [tolerance] - Допустимое расхождение источников (для чисел)
/// * [higherIsBetter] 
/// * [detailsSchema] - JSON Schema для details
@BuiltValue()
abstract class FeatureSpecValueSchema implements Built<FeatureSpecValueSchema, FeatureSpecValueSchemaBuilder> {
  @BuiltValueField(wireName: r'type')
  FeatureSpecValueSchemaTypeEnum get type;
  // enum typeEnum {  boolean,  number,  integer,  enum,  string,  };

  /// Единицы: m, min, dB, µg/m3, °C, floors, ...
  @BuiltValueField(wireName: r'unit')
  String? get unit;

  @BuiltValueField(wireName: r'enum_values')
  BuiltList<String>? get enumValues;

  /// Допустимое расхождение источников (для чисел)
  @BuiltValueField(wireName: r'tolerance')
  num? get tolerance;

  @BuiltValueField(wireName: r'higher_is_better')
  bool? get higherIsBetter;

  /// JSON Schema для details
  @BuiltValueField(wireName: r'details_schema')
  BuiltMap<String, JsonObject?>? get detailsSchema;

  FeatureSpecValueSchema._();

  factory FeatureSpecValueSchema([void updates(FeatureSpecValueSchemaBuilder b)]) = _$FeatureSpecValueSchema;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecValueSchemaBuilder b) => b
      ..tolerance = 0;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecValueSchema> get serializer => _$FeatureSpecValueSchemaSerializer();
}

class _$FeatureSpecValueSchemaSerializer implements PrimitiveSerializer<FeatureSpecValueSchema> {
  @override
  final Iterable<Type> types = const [FeatureSpecValueSchema, _$FeatureSpecValueSchema];

  @override
  final String wireName = r'FeatureSpecValueSchema';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecValueSchema object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'type';
    yield serializers.serialize(
      object.type,
      specifiedType: const FullType(FeatureSpecValueSchemaTypeEnum),
    );
    if (object.unit != null) {
      yield r'unit';
      yield serializers.serialize(
        object.unit,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.enumValues != null) {
      yield r'enum_values';
      yield serializers.serialize(
        object.enumValues,
        specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
      );
    }
    if (object.tolerance != null) {
      yield r'tolerance';
      yield serializers.serialize(
        object.tolerance,
        specifiedType: const FullType(num),
      );
    }
    if (object.higherIsBetter != null) {
      yield r'higher_is_better';
      yield serializers.serialize(
        object.higherIsBetter,
        specifiedType: const FullType.nullable(bool),
      );
    }
    if (object.detailsSchema != null) {
      yield r'details_schema';
      yield serializers.serialize(
        object.detailsSchema,
        specifiedType: const FullType.nullable(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecValueSchema object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecValueSchemaBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecValueSchemaTypeEnum),
          ) as FeatureSpecValueSchemaTypeEnum;
          result.type = valueDes;
          break;
        case r'unit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unit = valueDes;
          break;
        case r'enum_values':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
          ) as BuiltList<String>?;
          if (valueDes == null) continue;
          result.enumValues.replace(valueDes);
          break;
        case r'tolerance':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.tolerance = valueDes;
          break;
        case r'higher_is_better':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(bool),
          ) as bool?;
          if (valueDes == null) continue;
          result.higherIsBetter = valueDes;
          break;
        case r'details_schema':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>?;
          if (valueDes == null) continue;
          result.detailsSchema.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpecValueSchema deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecValueSchemaBuilder();
    final serializedList = (serialized as Iterable<Object?>).toList();
    final unhandled = <Object?>[];
    _deserializeProperties(
      serializers,
      serialized,
      specifiedType: specifiedType,
      serializedList: serializedList,
      unhandled: unhandled,
      result: result,
    );
    return result.build();
  }
}

class FeatureSpecValueSchemaTypeEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'boolean')
  static const FeatureSpecValueSchemaTypeEnum boolean = _$featureSpecValueSchemaTypeEnum_boolean;
  @BuiltValueEnumConst(wireName: r'number')
  static const FeatureSpecValueSchemaTypeEnum number = _$featureSpecValueSchemaTypeEnum_number;
  @BuiltValueEnumConst(wireName: r'integer')
  static const FeatureSpecValueSchemaTypeEnum integer = _$featureSpecValueSchemaTypeEnum_integer;
  @BuiltValueEnumConst(wireName: r'enum')
  static const FeatureSpecValueSchemaTypeEnum enum_ = _$featureSpecValueSchemaTypeEnum_enum_;
  @BuiltValueEnumConst(wireName: r'string')
  static const FeatureSpecValueSchemaTypeEnum string = _$featureSpecValueSchemaTypeEnum_string;

  static Serializer<FeatureSpecValueSchemaTypeEnum> get serializer => _$featureSpecValueSchemaTypeEnumSerializer;

  const FeatureSpecValueSchemaTypeEnum._(String name): super(name);

  static BuiltSet<FeatureSpecValueSchemaTypeEnum> get values => _$featureSpecValueSchemaTypeEnumValues;
  static FeatureSpecValueSchemaTypeEnum valueOf(String name) => _$featureSpecValueSchemaTypeEnumValueOf(name);
}

