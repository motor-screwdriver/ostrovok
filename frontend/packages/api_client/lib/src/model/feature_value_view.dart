//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/observation.dart';
import 'package:odin_api/src/model/conflict.dart';
import 'package:odin_api/src/model/feature_value.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_value_view.g.dart';

/// FeatureValueView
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
/// * [title] 
/// * [group] 
/// * [level] 
/// * [valueUnit] 
/// * [higherIsBetter] - Какое значение лучше для гостя (true — больше/«да»); null — не определено
/// * [unitLabel] 
/// * [observations] 
@BuiltValue()
abstract class FeatureValueView implements FeatureValue, Built<FeatureValueView, FeatureValueViewBuilder> {
  @BuiltValueField(wireName: r'level')
  String get level;

  @BuiltValueField(wireName: r'unit_label')
  String get unitLabel;

  @BuiltValueField(wireName: r'observations')
  BuiltList<Observation> get observations;

  @BuiltValueField(wireName: r'value_unit')
  String? get valueUnit;

  @BuiltValueField(wireName: r'title')
  String get title;

  /// Какое значение лучше для гостя (true — больше/«да»); null — не определено
  @BuiltValueField(wireName: r'higher_is_better')
  bool? get higherIsBetter;

  @BuiltValueField(wireName: r'group')
  String get group;

  FeatureValueView._();

  factory FeatureValueView([void updates(FeatureValueViewBuilder b)]) = _$FeatureValueView;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureValueViewBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureValueView> get serializer => _$FeatureValueViewSerializer();
}

class _$FeatureValueViewSerializer implements PrimitiveSerializer<FeatureValueView> {
  @override
  final Iterable<Type> types = const [FeatureValueView, _$FeatureValueView];

  @override
  final String wireName = r'FeatureValueView';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureValueView object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    yield r'level';
    yield serializers.serialize(
      object.level,
      specifiedType: const FullType(String),
    );
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    if (object.valueUnit != null) {
      yield r'value_unit';
      yield serializers.serialize(
        object.valueUnit,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'has_conflict';
    yield serializers.serialize(
      object.hasConflict,
      specifiedType: const FullType(bool),
    );
    yield r'version';
    yield serializers.serialize(
      object.version,
      specifiedType: const FullType(int),
    );
    yield r'unit_label';
    yield serializers.serialize(
      object.unitLabel,
      specifiedType: const FullType(String),
    );
    yield r'observations';
    yield serializers.serialize(
      object.observations,
      specifiedType: const FullType(BuiltList, [FullType(Observation)]),
    );
    yield r'observation_ids';
    yield serializers.serialize(
      object.observationIds,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    yield r'unit_id';
    yield serializers.serialize(
      object.unitId,
      specifiedType: const FullType(String),
    );
    if (object.details != null) {
      yield r'details';
      yield serializers.serialize(
        object.details,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    if (object.nextCheckAt != null) {
      yield r'next_check_at';
      yield serializers.serialize(
        object.nextCheckAt,
        specifiedType: const FullType.nullable(DateTime),
      );
    }
    if (object.higherIsBetter != null) {
      yield r'higher_is_better';
      yield serializers.serialize(
        object.higherIsBetter,
        specifiedType: const FullType.nullable(bool),
      );
    }
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    yield r'group';
    yield serializers.serialize(
      object.group,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(FeatureValueStatusEnum),
    );
    if (object.conflict != null) {
      yield r'conflict';
      yield serializers.serialize(
        object.conflict,
        specifiedType: const FullType.nullable(Conflict),
      );
    }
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
    FeatureValueView object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureValueViewBuilder result,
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
        case r'level':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.level = valueDes;
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'value_unit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.valueUnit = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'has_conflict':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.hasConflict = valueDes;
          break;
        case r'version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.version = valueDes;
          break;
        case r'unit_label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitLabel = valueDes;
          break;
        case r'observations':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Observation)]),
          ) as BuiltList<Observation>;
          result.observations.replace(valueDes);
          break;
        case r'observation_ids':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.observationIds.replace(valueDes);
          break;
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitId = valueDes;
          break;
        case r'details':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.details.replace(valueDes);
          break;
        case r'next_check_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.nextCheckAt = valueDes;
          break;
        case r'higher_is_better':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(bool),
          ) as bool?;
          if (valueDes == null) continue;
          result.higherIsBetter = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'group':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.group = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureValueStatusEnum),
          ) as FeatureValueStatusEnum;
          result.status = valueDes;
          break;
        case r'conflict':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Conflict),
          ) as Conflict?;
          if (valueDes == null) continue;
          result.conflict.replace(valueDes);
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
  FeatureValueView deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureValueViewBuilder();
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

class FeatureValueViewStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'known')
  static const FeatureValueViewStatusEnum known = _$featureValueViewStatusEnum_known;
  @BuiltValueEnumConst(wireName: r'unknown')
  static const FeatureValueViewStatusEnum unknown = _$featureValueViewStatusEnum_unknown;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const FeatureValueViewStatusEnum conflict = _$featureValueViewStatusEnum_conflict;
  @BuiltValueEnumConst(wireName: r'stale')
  static const FeatureValueViewStatusEnum stale = _$featureValueViewStatusEnum_stale;

  static Serializer<FeatureValueViewStatusEnum> get serializer => _$featureValueViewStatusEnumSerializer;

  const FeatureValueViewStatusEnum._(String name): super(name);

  static BuiltSet<FeatureValueViewStatusEnum> get values => _$featureValueViewStatusEnumValues;
  static FeatureValueViewStatusEnum valueOf(String name) => _$featureValueViewStatusEnumValueOf(name);
}

