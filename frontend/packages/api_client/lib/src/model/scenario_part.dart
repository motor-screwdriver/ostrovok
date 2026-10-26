//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'scenario_part.g.dart';

/// ScenarioPart
///
/// Properties:
/// * [featureCode] 
/// * [title] 
/// * [status] - состояние значения части
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [confidence] 
/// * [unitLabel] 
@BuiltValue()
abstract class ScenarioPart implements Built<ScenarioPart, ScenarioPartBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  /// состояние значения части
  @BuiltValueField(wireName: r'status')
  ScenarioPartStatusEnum get status;
  // enum statusEnum {  known,  stale,  conflict,  unknown,  };

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'confidence')
  num get confidence;

  @BuiltValueField(wireName: r'unit_label')
  String? get unitLabel;

  ScenarioPart._();

  factory ScenarioPart([void updates(ScenarioPartBuilder b)]) = _$ScenarioPart;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ScenarioPartBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ScenarioPart> get serializer => _$ScenarioPartSerializer();
}

class _$ScenarioPartSerializer implements PrimitiveSerializer<ScenarioPart> {
  @override
  final Iterable<Type> types = const [ScenarioPart, _$ScenarioPart];

  @override
  final String wireName = r'ScenarioPart';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ScenarioPart object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(ScenarioPartStatusEnum),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    if (object.unitLabel != null) {
      yield r'unit_label';
      yield serializers.serialize(
        object.unitLabel,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    ScenarioPart object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ScenarioPartBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ScenarioPartStatusEnum),
          ) as ScenarioPartStatusEnum;
          result.status = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'unit_label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unitLabel = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ScenarioPart deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ScenarioPartBuilder();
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

class ScenarioPartStatusEnum extends EnumClass {

  /// состояние значения части
  @BuiltValueEnumConst(wireName: r'known')
  static const ScenarioPartStatusEnum known = _$scenarioPartStatusEnum_known;
  /// состояние значения части
  @BuiltValueEnumConst(wireName: r'stale')
  static const ScenarioPartStatusEnum stale = _$scenarioPartStatusEnum_stale;
  /// состояние значения части
  @BuiltValueEnumConst(wireName: r'conflict')
  static const ScenarioPartStatusEnum conflict = _$scenarioPartStatusEnum_conflict;
  /// состояние значения части
  @BuiltValueEnumConst(wireName: r'unknown')
  static const ScenarioPartStatusEnum unknown = _$scenarioPartStatusEnum_unknown;

  static Serializer<ScenarioPartStatusEnum> get serializer => _$scenarioPartStatusEnumSerializer;

  const ScenarioPartStatusEnum._(String name): super(name);

  static BuiltSet<ScenarioPartStatusEnum> get values => _$scenarioPartStatusEnumValues;
  static ScenarioPartStatusEnum valueOf(String name) => _$scenarioPartStatusEnumValueOf(name);
}

