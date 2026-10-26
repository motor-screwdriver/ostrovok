//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'asked_fact.g.dart';

/// AskedFact
///
/// Properties:
/// * [featureCode] 
/// * [title] 
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [valueUnit] 
/// * [unitLabel] - Где измерено — «западный фасад, с 5-го этажа»
/// * [status] 
@BuiltValue()
abstract class AskedFact implements Built<AskedFact, AskedFactBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'value_unit')
  String? get valueUnit;

  /// Где измерено — «западный фасад, с 5-го этажа»
  @BuiltValueField(wireName: r'unit_label')
  String? get unitLabel;

  @BuiltValueField(wireName: r'status')
  AskedFactStatusEnum get status;
  // enum statusEnum {  known,  unknown,  conflict,  stale,  };

  AskedFact._();

  factory AskedFact([void updates(AskedFactBuilder b)]) = _$AskedFact;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AskedFactBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AskedFact> get serializer => _$AskedFactSerializer();
}

class _$AskedFactSerializer implements PrimitiveSerializer<AskedFact> {
  @override
  final Iterable<Type> types = const [AskedFact, _$AskedFact];

  @override
  final String wireName = r'AskedFact';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AskedFact object, {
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
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.valueUnit != null) {
      yield r'value_unit';
      yield serializers.serialize(
        object.valueUnit,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.unitLabel != null) {
      yield r'unit_label';
      yield serializers.serialize(
        object.unitLabel,
        specifiedType: const FullType(String),
      );
    }
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(AskedFactStatusEnum),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    AskedFact object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AskedFactBuilder result,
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
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'value_unit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.valueUnit = valueDes;
          break;
        case r'unit_label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitLabel = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AskedFactStatusEnum),
          ) as AskedFactStatusEnum;
          result.status = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AskedFact deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AskedFactBuilder();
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

class AskedFactStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'known')
  static const AskedFactStatusEnum known = _$askedFactStatusEnum_known;
  @BuiltValueEnumConst(wireName: r'unknown')
  static const AskedFactStatusEnum unknown = _$askedFactStatusEnum_unknown;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const AskedFactStatusEnum conflict = _$askedFactStatusEnum_conflict;
  @BuiltValueEnumConst(wireName: r'stale')
  static const AskedFactStatusEnum stale = _$askedFactStatusEnum_stale;

  static Serializer<AskedFactStatusEnum> get serializer => _$askedFactStatusEnumSerializer;

  const AskedFactStatusEnum._(String name): super(name);

  static BuiltSet<AskedFactStatusEnum> get values => _$askedFactStatusEnumValues;
  static AskedFactStatusEnum valueOf(String name) => _$askedFactStatusEnumValueOf(name);
}

