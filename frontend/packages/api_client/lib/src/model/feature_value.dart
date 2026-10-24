//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/conflict.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_value.g.dart';

/// FeatureValue
///
/// Properties:
/// * [unitId] 
/// * [featureCode] 
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [details] 
/// * [confidence] 
/// * [status] 
/// * [hasConflict] 
/// * [conflict] 
/// * [observationIds] 
/// * [nextCheckAt] 
/// * [version] 
/// * [updatedAt] 
@BuiltValue(instantiable: false)
abstract class FeatureValue  {
  @BuiltValueField(wireName: r'unit_id')
  String get unitId;

  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'details')
  BuiltMap<String, JsonObject?>? get details;

  @BuiltValueField(wireName: r'confidence')
  num get confidence;

  @BuiltValueField(wireName: r'status')
  FeatureValueStatusEnum get status;
  // enum statusEnum {  known,  unknown,  conflict,  stale,  };

  @BuiltValueField(wireName: r'has_conflict')
  bool get hasConflict;

  @BuiltValueField(wireName: r'conflict')
  Conflict? get conflict;

  @BuiltValueField(wireName: r'observation_ids')
  BuiltList<String> get observationIds;

  @BuiltValueField(wireName: r'next_check_at')
  DateTime? get nextCheckAt;

  @BuiltValueField(wireName: r'version')
  int get version;

  @BuiltValueField(wireName: r'updated_at')
  DateTime? get updatedAt;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureValue> get serializer => _$FeatureValueSerializer();
}

class _$FeatureValueSerializer implements PrimitiveSerializer<FeatureValue> {
  @override
  final Iterable<Type> types = const [FeatureValue];

  @override
  final String wireName = r'FeatureValue';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureValue object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'unit_id';
    yield serializers.serialize(
      object.unitId,
      specifiedType: const FullType(String),
    );
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.details != null) {
      yield r'details';
      yield serializers.serialize(
        object.details,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(FeatureValueStatusEnum),
    );
    yield r'has_conflict';
    yield serializers.serialize(
      object.hasConflict,
      specifiedType: const FullType(bool),
    );
    if (object.conflict != null) {
      yield r'conflict';
      yield serializers.serialize(
        object.conflict,
        specifiedType: const FullType.nullable(Conflict),
      );
    }
    yield r'observation_ids';
    yield serializers.serialize(
      object.observationIds,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    if (object.nextCheckAt != null) {
      yield r'next_check_at';
      yield serializers.serialize(
        object.nextCheckAt,
        specifiedType: const FullType.nullable(DateTime),
      );
    }
    yield r'version';
    yield serializers.serialize(
      object.version,
      specifiedType: const FullType(int),
    );
    if (object.updatedAt != null) {
      yield r'updated_at';
      yield serializers.serialize(
        object.updatedAt,
        specifiedType: const FullType(DateTime),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureValue object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  @override
  FeatureValue deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return serializers.deserialize(serialized, specifiedType: FullType($FeatureValue)) as $FeatureValue;
  }
}

/// a concrete implementation of [FeatureValue], since [FeatureValue] is not instantiable
@BuiltValue(instantiable: true)
abstract class $FeatureValue implements FeatureValue, Built<$FeatureValue, $FeatureValueBuilder> {
  $FeatureValue._();

  factory $FeatureValue([void Function($FeatureValueBuilder)? updates]) = _$$FeatureValue;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults($FeatureValueBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<$FeatureValue> get serializer => _$$FeatureValueSerializer();
}

class _$$FeatureValueSerializer implements PrimitiveSerializer<$FeatureValue> {
  @override
  final Iterable<Type> types = const [$FeatureValue, _$$FeatureValue];

  @override
  final String wireName = r'$FeatureValue';

  @override
  Object serialize(
    Serializers serializers,
    $FeatureValue object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return serializers.serialize(object, specifiedType: FullType(FeatureValue))!;
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureValueBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitId = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'details':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.details.replace(valueDes);
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureValueStatusEnum),
          ) as FeatureValueStatusEnum;
          result.status = valueDes;
          break;
        case r'has_conflict':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.hasConflict = valueDes;
          break;
        case r'conflict':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Conflict),
          ) as Conflict?;
          if (valueDes == null) continue;
          result.conflict.replace(valueDes);
          break;
        case r'observation_ids':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.observationIds.replace(valueDes);
          break;
        case r'next_check_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.nextCheckAt = valueDes;
          break;
        case r'version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.version = valueDes;
          break;
        case r'updated_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.updatedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  $FeatureValue deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = $FeatureValueBuilder();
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

class FeatureValueStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'known')
  static const FeatureValueStatusEnum known = _$featureValueStatusEnum_known;
  @BuiltValueEnumConst(wireName: r'unknown')
  static const FeatureValueStatusEnum unknown = _$featureValueStatusEnum_unknown;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const FeatureValueStatusEnum conflict = _$featureValueStatusEnum_conflict;
  @BuiltValueEnumConst(wireName: r'stale')
  static const FeatureValueStatusEnum stale = _$featureValueStatusEnum_stale;

  static Serializer<FeatureValueStatusEnum> get serializer => _$featureValueStatusEnumSerializer;

  const FeatureValueStatusEnum._(String name): super(name);

  static BuiltSet<FeatureValueStatusEnum> get values => _$featureValueStatusEnumValues;
  static FeatureValueStatusEnum valueOf(String name) => _$featureValueStatusEnumValueOf(name);
}

