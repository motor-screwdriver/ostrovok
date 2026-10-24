//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotelier_answer.g.dart';

/// HotelierAnswer
///
/// Properties:
/// * [text] 
@BuiltValue()
abstract class HotelierAnswer implements Built<HotelierAnswer, HotelierAnswerBuilder> {
  @BuiltValueField(wireName: r'text')
  String get text;

  HotelierAnswer._();

  factory HotelierAnswer([void updates(HotelierAnswerBuilder b)]) = _$HotelierAnswer;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelierAnswerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelierAnswer> get serializer => _$HotelierAnswerSerializer();
}

class _$HotelierAnswerSerializer implements PrimitiveSerializer<HotelierAnswer> {
  @override
  final Iterable<Type> types = const [HotelierAnswer, _$HotelierAnswer];

  @override
  final String wireName = r'HotelierAnswer';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelierAnswer object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelierAnswer object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelierAnswerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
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
  HotelierAnswer deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelierAnswerBuilder();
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

