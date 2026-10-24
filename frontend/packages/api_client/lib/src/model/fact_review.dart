//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'fact_review.g.dart';

/// FactReview
///
/// Properties:
/// * [action] 
/// * [unitId] 
/// * [expectedVersion] - version из FeatureValue; не совпало -> 409
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [text] - Исправление свободным текстом (разберёт агент)
@BuiltValue()
abstract class FactReview implements Built<FactReview, FactReviewBuilder> {
  @BuiltValueField(wireName: r'action')
  FactReviewActionEnum get action;
  // enum actionEnum {  confirm,  correct,  };

  @BuiltValueField(wireName: r'unit_id')
  String? get unitId;

  /// version из FeatureValue; не совпало -> 409
  @BuiltValueField(wireName: r'expected_version')
  int get expectedVersion;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  /// Исправление свободным текстом (разберёт агент)
  @BuiltValueField(wireName: r'text')
  String? get text;

  FactReview._();

  factory FactReview([void updates(FactReviewBuilder b)]) = _$FactReview;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FactReviewBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FactReview> get serializer => _$FactReviewSerializer();
}

class _$FactReviewSerializer implements PrimitiveSerializer<FactReview> {
  @override
  final Iterable<Type> types = const [FactReview, _$FactReview];

  @override
  final String wireName = r'FactReview';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FactReview object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'action';
    yield serializers.serialize(
      object.action,
      specifiedType: const FullType(FactReviewActionEnum),
    );
    if (object.unitId != null) {
      yield r'unit_id';
      yield serializers.serialize(
        object.unitId,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'expected_version';
    yield serializers.serialize(
      object.expectedVersion,
      specifiedType: const FullType(int),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.text != null) {
      yield r'text';
      yield serializers.serialize(
        object.text,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FactReview object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FactReviewBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'action':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FactReviewActionEnum),
          ) as FactReviewActionEnum;
          result.action = valueDes;
          break;
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unitId = valueDes;
          break;
        case r'expected_version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.expectedVersion = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.text = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FactReview deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FactReviewBuilder();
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

class FactReviewActionEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'confirm')
  static const FactReviewActionEnum confirm = _$factReviewActionEnum_confirm;
  @BuiltValueEnumConst(wireName: r'correct')
  static const FactReviewActionEnum correct = _$factReviewActionEnum_correct;

  static Serializer<FactReviewActionEnum> get serializer => _$factReviewActionEnumSerializer;

  const FactReviewActionEnum._(String name): super(name);

  static BuiltSet<FactReviewActionEnum> get values => _$factReviewActionEnumValues;
  static FactReviewActionEnum valueOf(String name) => _$factReviewActionEnumValueOf(name);
}

