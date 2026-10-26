//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'chat_question.g.dart';

/// ChatQuestion
///
/// Properties:
/// * [question] - Последняя формулировка вопроса гостя
/// * [timesAsked] 
/// * [lastAt] 
@BuiltValue()
abstract class ChatQuestion implements Built<ChatQuestion, ChatQuestionBuilder> {
  /// Последняя формулировка вопроса гостя
  @BuiltValueField(wireName: r'question')
  String get question;

  @BuiltValueField(wireName: r'times_asked')
  int get timesAsked;

  @BuiltValueField(wireName: r'last_at')
  DateTime get lastAt;

  ChatQuestion._();

  factory ChatQuestion([void updates(ChatQuestionBuilder b)]) = _$ChatQuestion;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ChatQuestionBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ChatQuestion> get serializer => _$ChatQuestionSerializer();
}

class _$ChatQuestionSerializer implements PrimitiveSerializer<ChatQuestion> {
  @override
  final Iterable<Type> types = const [ChatQuestion, _$ChatQuestion];

  @override
  final String wireName = r'ChatQuestion';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ChatQuestion object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'question';
    yield serializers.serialize(
      object.question,
      specifiedType: const FullType(String),
    );
    yield r'times_asked';
    yield serializers.serialize(
      object.timesAsked,
      specifiedType: const FullType(int),
    );
    yield r'last_at';
    yield serializers.serialize(
      object.lastAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    ChatQuestion object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ChatQuestionBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'question':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.question = valueDes;
          break;
        case r'times_asked':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.timesAsked = valueDes;
          break;
        case r'last_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.lastAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ChatQuestion deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ChatQuestionBuilder();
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

