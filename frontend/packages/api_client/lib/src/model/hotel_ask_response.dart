//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/asked_fact.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotel_ask_response.g.dart';

/// HotelAskResponse
///
/// Properties:
/// * [hotelId] 
/// * [question] 
/// * [answer] - 1-3 предложения по-русски только по фактам отеля
/// * [generatedBy] - fallback — детерминированный ответ по данным
/// * [facts] - Факты карточки, на которые опирается ответ
@BuiltValue()
abstract class HotelAskResponse implements Built<HotelAskResponse, HotelAskResponseBuilder> {
  @BuiltValueField(wireName: r'hotel_id')
  String get hotelId;

  @BuiltValueField(wireName: r'question')
  String get question;

  /// 1-3 предложения по-русски только по фактам отеля
  @BuiltValueField(wireName: r'answer')
  String get answer;

  /// fallback — детерминированный ответ по данным
  @BuiltValueField(wireName: r'generated_by')
  HotelAskResponseGeneratedByEnum get generatedBy;
  // enum generatedByEnum {  llm,  cassette,  fallback,  };

  /// Факты карточки, на которые опирается ответ
  @BuiltValueField(wireName: r'facts')
  BuiltList<AskedFact> get facts;

  HotelAskResponse._();

  factory HotelAskResponse([void updates(HotelAskResponseBuilder b)]) = _$HotelAskResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelAskResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelAskResponse> get serializer => _$HotelAskResponseSerializer();
}

class _$HotelAskResponseSerializer implements PrimitiveSerializer<HotelAskResponse> {
  @override
  final Iterable<Type> types = const [HotelAskResponse, _$HotelAskResponse];

  @override
  final String wireName = r'HotelAskResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelAskResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel_id';
    yield serializers.serialize(
      object.hotelId,
      specifiedType: const FullType(String),
    );
    yield r'question';
    yield serializers.serialize(
      object.question,
      specifiedType: const FullType(String),
    );
    yield r'answer';
    yield serializers.serialize(
      object.answer,
      specifiedType: const FullType(String),
    );
    yield r'generated_by';
    yield serializers.serialize(
      object.generatedBy,
      specifiedType: const FullType(HotelAskResponseGeneratedByEnum),
    );
    yield r'facts';
    yield serializers.serialize(
      object.facts,
      specifiedType: const FullType(BuiltList, [FullType(AskedFact)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelAskResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelAskResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'hotel_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.hotelId = valueDes;
          break;
        case r'question':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.question = valueDes;
          break;
        case r'answer':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.answer = valueDes;
          break;
        case r'generated_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelAskResponseGeneratedByEnum),
          ) as HotelAskResponseGeneratedByEnum;
          result.generatedBy = valueDes;
          break;
        case r'facts':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(AskedFact)]),
          ) as BuiltList<AskedFact>;
          result.facts.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelAskResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelAskResponseBuilder();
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

class HotelAskResponseGeneratedByEnum extends EnumClass {

  /// fallback — детерминированный ответ по данным
  @BuiltValueEnumConst(wireName: r'llm')
  static const HotelAskResponseGeneratedByEnum llm = _$hotelAskResponseGeneratedByEnum_llm;
  /// fallback — детерминированный ответ по данным
  @BuiltValueEnumConst(wireName: r'cassette')
  static const HotelAskResponseGeneratedByEnum cassette = _$hotelAskResponseGeneratedByEnum_cassette;
  /// fallback — детерминированный ответ по данным
  @BuiltValueEnumConst(wireName: r'fallback')
  static const HotelAskResponseGeneratedByEnum fallback = _$hotelAskResponseGeneratedByEnum_fallback;

  static Serializer<HotelAskResponseGeneratedByEnum> get serializer => _$hotelAskResponseGeneratedByEnumSerializer;

  const HotelAskResponseGeneratedByEnum._(String name): super(name);

  static BuiltSet<HotelAskResponseGeneratedByEnum> get values => _$hotelAskResponseGeneratedByEnumValues;
  static HotelAskResponseGeneratedByEnum valueOf(String name) => _$hotelAskResponseGeneratedByEnumValueOf(name);
}

