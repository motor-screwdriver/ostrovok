//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/missed_query.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/hotelier_passport_readiness.dart';
import 'package:odin_api/src/model/chat_question.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotelier_passport.g.dart';

/// HotelierPassport
///
/// Properties:
/// * [readiness] 
/// * [missedQueries] - Запросы гостей, где отель был в выдаче, но по условию у него нет данных
/// * [chatQuestions] - Вопросы гостей в чате отеля, оставшиеся без фактов в карточке
@BuiltValue()
abstract class HotelierPassport implements Built<HotelierPassport, HotelierPassportBuilder> {
  @BuiltValueField(wireName: r'readiness')
  HotelierPassportReadiness get readiness;

  /// Запросы гостей, где отель был в выдаче, но по условию у него нет данных
  @BuiltValueField(wireName: r'missed_queries')
  BuiltList<MissedQuery> get missedQueries;

  /// Вопросы гостей в чате отеля, оставшиеся без фактов в карточке
  @BuiltValueField(wireName: r'chat_questions')
  BuiltList<ChatQuestion> get chatQuestions;

  HotelierPassport._();

  factory HotelierPassport([void updates(HotelierPassportBuilder b)]) = _$HotelierPassport;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelierPassportBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelierPassport> get serializer => _$HotelierPassportSerializer();
}

class _$HotelierPassportSerializer implements PrimitiveSerializer<HotelierPassport> {
  @override
  final Iterable<Type> types = const [HotelierPassport, _$HotelierPassport];

  @override
  final String wireName = r'HotelierPassport';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelierPassport object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'readiness';
    yield serializers.serialize(
      object.readiness,
      specifiedType: const FullType(HotelierPassportReadiness),
    );
    yield r'missed_queries';
    yield serializers.serialize(
      object.missedQueries,
      specifiedType: const FullType(BuiltList, [FullType(MissedQuery)]),
    );
    yield r'chat_questions';
    yield serializers.serialize(
      object.chatQuestions,
      specifiedType: const FullType(BuiltList, [FullType(ChatQuestion)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelierPassport object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelierPassportBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'readiness':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelierPassportReadiness),
          ) as HotelierPassportReadiness;
          result.readiness.replace(valueDes);
          break;
        case r'missed_queries':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(MissedQuery)]),
          ) as BuiltList<MissedQuery>;
          result.missedQueries.replace(valueDes);
          break;
        case r'chat_questions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(ChatQuestion)]),
          ) as BuiltList<ChatQuestion>;
          result.chatQuestions.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelierPassport deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelierPassportBuilder();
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

