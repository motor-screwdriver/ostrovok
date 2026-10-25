//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'condition.g.dart';

/// Condition
///
/// Properties:
/// * [featureCode] 
/// * [op] 
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [detail] - Сравнивать не скаляр, а details[detail] (напр. pets_allowed.max_weight_kg >= 10)
/// * [values] - Для op=in
/// * [sourceText] - Фрагмент запроса, из которого взято условие
/// * [hard] - Явное жёсткое ограничение; остальные must влияют на важность
/// * [group] - Группа альтернатив («бассейн или завтрак»): условия с одним group (в одном списке must/nice) — достаточно выполнить любое. Старые клиенты без поддержки читают их как обычные условия.
@BuiltValue()
abstract class Condition implements Built<Condition, ConditionBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'op')
  ConditionOpEnum get op;
  // enum opEnum {  eq,  neq,  lte,  gte,  in,  };

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  /// Сравнивать не скаляр, а details[detail] (напр. pets_allowed.max_weight_kg >= 10)
  @BuiltValueField(wireName: r'detail')
  String? get detail;

  /// Для op=in
  @BuiltValueField(wireName: r'values')
  BuiltList<String>? get values;

  /// Фрагмент запроса, из которого взято условие
  @BuiltValueField(wireName: r'source_text')
  String? get sourceText;

  /// Явное жёсткое ограничение; остальные must влияют на важность
  @BuiltValueField(wireName: r'hard')
  bool? get hard;

  /// Группа альтернатив («бассейн или завтрак»): условия с одним group (в одном списке must/nice) — достаточно выполнить любое. Старые клиенты без поддержки читают их как обычные условия.
  @BuiltValueField(wireName: r'group')
  String? get group;

  Condition._();

  factory Condition([void updates(ConditionBuilder b)]) = _$Condition;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ConditionBuilder b) => b
      ..hard = false;

  @BuiltValueSerializer(custom: true)
  static Serializer<Condition> get serializer => _$ConditionSerializer();
}

class _$ConditionSerializer implements PrimitiveSerializer<Condition> {
  @override
  final Iterable<Type> types = const [Condition, _$Condition];

  @override
  final String wireName = r'Condition';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Condition object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    yield r'op';
    yield serializers.serialize(
      object.op,
      specifiedType: const FullType(ConditionOpEnum),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.detail != null) {
      yield r'detail';
      yield serializers.serialize(
        object.detail,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.values != null) {
      yield r'values';
      yield serializers.serialize(
        object.values,
        specifiedType: const FullType(BuiltList, [FullType(String)]),
      );
    }
    if (object.sourceText != null) {
      yield r'source_text';
      yield serializers.serialize(
        object.sourceText,
        specifiedType: const FullType(String),
      );
    }
    if (object.hard != null) {
      yield r'hard';
      yield serializers.serialize(
        object.hard,
        specifiedType: const FullType(bool),
      );
    }
    if (object.group != null) {
      yield r'group';
      yield serializers.serialize(
        object.group,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    Condition object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ConditionBuilder result,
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
        case r'op':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ConditionOpEnum),
          ) as ConditionOpEnum;
          result.op = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'detail':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.detail = valueDes;
          break;
        case r'values':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.values.replace(valueDes);
          break;
        case r'source_text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.sourceText = valueDes;
          break;
        case r'hard':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.hard = valueDes;
          break;
        case r'group':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.group = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Condition deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ConditionBuilder();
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

class ConditionOpEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'eq')
  static const ConditionOpEnum eq = _$conditionOpEnum_eq;
  @BuiltValueEnumConst(wireName: r'neq')
  static const ConditionOpEnum neq = _$conditionOpEnum_neq;
  @BuiltValueEnumConst(wireName: r'lte')
  static const ConditionOpEnum lte = _$conditionOpEnum_lte;
  @BuiltValueEnumConst(wireName: r'gte')
  static const ConditionOpEnum gte = _$conditionOpEnum_gte;
  @BuiltValueEnumConst(wireName: r'in')
  static const ConditionOpEnum in_ = _$conditionOpEnum_in_;

  static Serializer<ConditionOpEnum> get serializer => _$conditionOpEnumSerializer;

  const ConditionOpEnum._(String name): super(name);

  static BuiltSet<ConditionOpEnum> get values => _$conditionOpEnumValues;
  static ConditionOpEnum valueOf(String name) => _$conditionOpEnumValueOf(name);
}

