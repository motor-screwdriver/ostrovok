//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/scenario_part.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_match.g.dart';

/// FeatureMatch
///
/// Properties:
/// * [featureCode] 
/// * [title] 
/// * [status] 
/// * [required_] - true для must-условий
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [details] 
/// * [unit] - Единицы значения
/// * [confidence] 
/// * [unitId] 
/// * [unitLabel] - Например: западный фасад, с 5-го этажа
/// * [observationIds] 
/// * [parts] - Части составного признака-сценария с лучшими юнитами этого отеля
@BuiltValue()
abstract class FeatureMatch implements Built<FeatureMatch, FeatureMatchBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'status')
  FeatureMatchStatusEnum get status;
  // enum statusEnum {  match,  mismatch,  unknown,  conflict,  };

  /// true для must-условий
  @BuiltValueField(wireName: r'required')
  bool? get required_;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'details')
  BuiltMap<String, JsonObject?>? get details;

  /// Единицы значения
  @BuiltValueField(wireName: r'unit')
  String? get unit;

  @BuiltValueField(wireName: r'confidence')
  num get confidence;

  @BuiltValueField(wireName: r'unit_id')
  String? get unitId;

  /// Например: западный фасад, с 5-го этажа
  @BuiltValueField(wireName: r'unit_label')
  String? get unitLabel;

  @BuiltValueField(wireName: r'observation_ids')
  BuiltList<String> get observationIds;

  /// Части составного признака-сценария с лучшими юнитами этого отеля
  @BuiltValueField(wireName: r'parts')
  BuiltList<ScenarioPart>? get parts;

  FeatureMatch._();

  factory FeatureMatch([void updates(FeatureMatchBuilder b)]) = _$FeatureMatch;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureMatchBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureMatch> get serializer => _$FeatureMatchSerializer();
}

class _$FeatureMatchSerializer implements PrimitiveSerializer<FeatureMatch> {
  @override
  final Iterable<Type> types = const [FeatureMatch, _$FeatureMatch];

  @override
  final String wireName = r'FeatureMatch';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureMatch object, {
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
      specifiedType: const FullType(FeatureMatchStatusEnum),
    );
    if (object.required_ != null) {
      yield r'required';
      yield serializers.serialize(
        object.required_,
        specifiedType: const FullType(bool),
      );
    }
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
    if (object.unit != null) {
      yield r'unit';
      yield serializers.serialize(
        object.unit,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    if (object.unitId != null) {
      yield r'unit_id';
      yield serializers.serialize(
        object.unitId,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.unitLabel != null) {
      yield r'unit_label';
      yield serializers.serialize(
        object.unitLabel,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'observation_ids';
    yield serializers.serialize(
      object.observationIds,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    if (object.parts != null) {
      yield r'parts';
      yield serializers.serialize(
        object.parts,
        specifiedType: const FullType(BuiltList, [FullType(ScenarioPart)]),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureMatch object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureMatchBuilder result,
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
            specifiedType: const FullType(FeatureMatchStatusEnum),
          ) as FeatureMatchStatusEnum;
          result.status = valueDes;
          break;
        case r'required':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.required_ = valueDes;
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
        case r'unit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unit = valueDes;
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unitId = valueDes;
          break;
        case r'unit_label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unitLabel = valueDes;
          break;
        case r'observation_ids':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.observationIds.replace(valueDes);
          break;
        case r'parts':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(ScenarioPart)]),
          ) as BuiltList<ScenarioPart>;
          result.parts.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureMatch deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureMatchBuilder();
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

class FeatureMatchStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'match')
  static const FeatureMatchStatusEnum match = _$featureMatchStatusEnum_match;
  @BuiltValueEnumConst(wireName: r'mismatch')
  static const FeatureMatchStatusEnum mismatch = _$featureMatchStatusEnum_mismatch;
  @BuiltValueEnumConst(wireName: r'unknown')
  static const FeatureMatchStatusEnum unknown = _$featureMatchStatusEnum_unknown;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const FeatureMatchStatusEnum conflict = _$featureMatchStatusEnum_conflict;

  static Serializer<FeatureMatchStatusEnum> get serializer => _$featureMatchStatusEnumSerializer;

  const FeatureMatchStatusEnum._(String name): super(name);

  static BuiltSet<FeatureMatchStatusEnum> get values => _$featureMatchStatusEnumValues;
  static FeatureMatchStatusEnum valueOf(String name) => _$featureMatchStatusEnumValueOf(name);
}

