//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/ask_turn.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotel_ask_request.g.dart';

/// HotelAskRequest
///
/// Properties:
/// * [question] 
/// * [history] - Прошлые вопросы-ответы диалога (агент помнит контекст)
@BuiltValue()
abstract class HotelAskRequest implements Built<HotelAskRequest, HotelAskRequestBuilder> {
  @BuiltValueField(wireName: r'question')
  String get question;

  /// Прошлые вопросы-ответы диалога (агент помнит контекст)
  @BuiltValueField(wireName: r'history')
  BuiltList<AskTurn>? get history;

  HotelAskRequest._();

  factory HotelAskRequest([void updates(HotelAskRequestBuilder b)]) = _$HotelAskRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelAskRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelAskRequest> get serializer => _$HotelAskRequestSerializer();
}

class _$HotelAskRequestSerializer implements PrimitiveSerializer<HotelAskRequest> {
  @override
  final Iterable<Type> types = const [HotelAskRequest, _$HotelAskRequest];

  @override
  final String wireName = r'HotelAskRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelAskRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'question';
    yield serializers.serialize(
      object.question,
      specifiedType: const FullType(String),
    );
    if (object.history != null) {
      yield r'history';
      yield serializers.serialize(
        object.history,
        specifiedType: const FullType(BuiltList, [FullType(AskTurn)]),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelAskRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelAskRequestBuilder result,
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
        case r'history':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(AskTurn)]),
          ) as BuiltList<AskTurn>;
          result.history.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelAskRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelAskRequestBuilder();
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

