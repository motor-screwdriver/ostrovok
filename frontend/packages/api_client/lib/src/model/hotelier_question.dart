//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotelier_question.g.dart';

/// HotelierQuestion
///
/// Properties:
/// * [id] 
/// * [hotelId] 
/// * [featureCode] 
/// * [featureTitle] 
/// * [unitId] 
/// * [unitLabel] - Подпись юнита: «северо-западный фасад», «весь отель»
/// * [reason] 
/// * [demand] - Сколько поисков за 30 дней спрашивали этот признак, когда отель был в выдаче; список вопросов — по убыванию
/// * [question] 
/// * [context] 
/// * [status] 
/// * [answerText] 
/// * [parsed] - Как агент разложил ответ: {understood, value, details, fields, note}
/// * [answeredBy] 
/// * [createdAt] 
/// * [answeredAt] 
@BuiltValue()
abstract class HotelierQuestion implements Built<HotelierQuestion, HotelierQuestionBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'hotel_id')
  String get hotelId;

  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'feature_title')
  String? get featureTitle;

  @BuiltValueField(wireName: r'unit_id')
  String? get unitId;

  /// Подпись юнита: «северо-западный фасад», «весь отель»
  @BuiltValueField(wireName: r'unit_label')
  String? get unitLabel;

  @BuiltValueField(wireName: r'reason')
  HotelierQuestionReasonEnum get reason;
  // enum reasonEnum {  missing,  low_confidence,  conflict,  manual,  stale,  };

  /// Сколько поисков за 30 дней спрашивали этот признак, когда отель был в выдаче; список вопросов — по убыванию
  @BuiltValueField(wireName: r'demand')
  int? get demand;

  @BuiltValueField(wireName: r'question')
  String get question;

  @BuiltValueField(wireName: r'context')
  BuiltMap<String, JsonObject?>? get context;

  @BuiltValueField(wireName: r'status')
  HotelierQuestionStatusEnum get status;
  // enum statusEnum {  open,  parsing,  answered,  closed,  };

  @BuiltValueField(wireName: r'answer_text')
  String? get answerText;

  /// Как агент разложил ответ: {understood, value, details, fields, note}
  @BuiltValueField(wireName: r'parsed')
  BuiltMap<String, JsonObject?>? get parsed;

  @BuiltValueField(wireName: r'answered_by')
  HotelierQuestionAnsweredByEnum? get answeredBy;
  // enum answeredByEnum {  hotelier,  simulator,  ,  };

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'answered_at')
  DateTime? get answeredAt;

  HotelierQuestion._();

  factory HotelierQuestion([void updates(HotelierQuestionBuilder b)]) = _$HotelierQuestion;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelierQuestionBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelierQuestion> get serializer => _$HotelierQuestionSerializer();
}

class _$HotelierQuestionSerializer implements PrimitiveSerializer<HotelierQuestion> {
  @override
  final Iterable<Type> types = const [HotelierQuestion, _$HotelierQuestion];

  @override
  final String wireName = r'HotelierQuestion';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelierQuestion object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'hotel_id';
    yield serializers.serialize(
      object.hotelId,
      specifiedType: const FullType(String),
    );
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    if (object.featureTitle != null) {
      yield r'feature_title';
      yield serializers.serialize(
        object.featureTitle,
        specifiedType: const FullType(String),
      );
    }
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
    yield r'reason';
    yield serializers.serialize(
      object.reason,
      specifiedType: const FullType(HotelierQuestionReasonEnum),
    );
    if (object.demand != null) {
      yield r'demand';
      yield serializers.serialize(
        object.demand,
        specifiedType: const FullType(int),
      );
    }
    yield r'question';
    yield serializers.serialize(
      object.question,
      specifiedType: const FullType(String),
    );
    if (object.context != null) {
      yield r'context';
      yield serializers.serialize(
        object.context,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(HotelierQuestionStatusEnum),
    );
    if (object.answerText != null) {
      yield r'answer_text';
      yield serializers.serialize(
        object.answerText,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.parsed != null) {
      yield r'parsed';
      yield serializers.serialize(
        object.parsed,
        specifiedType: const FullType.nullable(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    if (object.answeredBy != null) {
      yield r'answered_by';
      yield serializers.serialize(
        object.answeredBy,
        specifiedType: const FullType.nullable(HotelierQuestionAnsweredByEnum),
      );
    }
    yield r'created_at';
    yield serializers.serialize(
      object.createdAt,
      specifiedType: const FullType(DateTime),
    );
    if (object.answeredAt != null) {
      yield r'answered_at';
      yield serializers.serialize(
        object.answeredAt,
        specifiedType: const FullType.nullable(DateTime),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelierQuestion object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelierQuestionBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.id = valueDes;
          break;
        case r'hotel_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.hotelId = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'feature_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureTitle = valueDes;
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
        case r'reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelierQuestionReasonEnum),
          ) as HotelierQuestionReasonEnum;
          result.reason = valueDes;
          break;
        case r'demand':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.demand = valueDes;
          break;
        case r'question':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.question = valueDes;
          break;
        case r'context':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.context.replace(valueDes);
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelierQuestionStatusEnum),
          ) as HotelierQuestionStatusEnum;
          result.status = valueDes;
          break;
        case r'answer_text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.answerText = valueDes;
          break;
        case r'parsed':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>?;
          if (valueDes == null) continue;
          result.parsed.replace(valueDes);
          break;
        case r'answered_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(HotelierQuestionAnsweredByEnum),
          ) as HotelierQuestionAnsweredByEnum?;
          if (valueDes == null) continue;
          result.answeredBy = valueDes;
          break;
        case r'created_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.createdAt = valueDes;
          break;
        case r'answered_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.answeredAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelierQuestion deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelierQuestionBuilder();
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

class HotelierQuestionReasonEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'missing')
  static const HotelierQuestionReasonEnum missing = _$hotelierQuestionReasonEnum_missing;
  @BuiltValueEnumConst(wireName: r'low_confidence')
  static const HotelierQuestionReasonEnum lowConfidence = _$hotelierQuestionReasonEnum_lowConfidence;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const HotelierQuestionReasonEnum conflict = _$hotelierQuestionReasonEnum_conflict;
  @BuiltValueEnumConst(wireName: r'manual')
  static const HotelierQuestionReasonEnum manual = _$hotelierQuestionReasonEnum_manual;
  @BuiltValueEnumConst(wireName: r'stale')
  static const HotelierQuestionReasonEnum stale = _$hotelierQuestionReasonEnum_stale;

  static Serializer<HotelierQuestionReasonEnum> get serializer => _$hotelierQuestionReasonEnumSerializer;

  const HotelierQuestionReasonEnum._(String name): super(name);

  static BuiltSet<HotelierQuestionReasonEnum> get values => _$hotelierQuestionReasonEnumValues;
  static HotelierQuestionReasonEnum valueOf(String name) => _$hotelierQuestionReasonEnumValueOf(name);
}

class HotelierQuestionStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'open')
  static const HotelierQuestionStatusEnum open = _$hotelierQuestionStatusEnum_open;
  @BuiltValueEnumConst(wireName: r'parsing')
  static const HotelierQuestionStatusEnum parsing = _$hotelierQuestionStatusEnum_parsing;
  @BuiltValueEnumConst(wireName: r'answered')
  static const HotelierQuestionStatusEnum answered = _$hotelierQuestionStatusEnum_answered;
  @BuiltValueEnumConst(wireName: r'closed')
  static const HotelierQuestionStatusEnum closed = _$hotelierQuestionStatusEnum_closed;

  static Serializer<HotelierQuestionStatusEnum> get serializer => _$hotelierQuestionStatusEnumSerializer;

  const HotelierQuestionStatusEnum._(String name): super(name);

  static BuiltSet<HotelierQuestionStatusEnum> get values => _$hotelierQuestionStatusEnumValues;
  static HotelierQuestionStatusEnum valueOf(String name) => _$hotelierQuestionStatusEnumValueOf(name);
}

class HotelierQuestionAnsweredByEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'hotelier')
  static const HotelierQuestionAnsweredByEnum hotelier = _$hotelierQuestionAnsweredByEnum_hotelier;
  @BuiltValueEnumConst(wireName: r'simulator')
  static const HotelierQuestionAnsweredByEnum simulator = _$hotelierQuestionAnsweredByEnum_simulator;

  static Serializer<HotelierQuestionAnsweredByEnum> get serializer => _$hotelierQuestionAnsweredByEnumSerializer;

  const HotelierQuestionAnsweredByEnum._(String name): super(name);

  static BuiltSet<HotelierQuestionAnsweredByEnum> get values => _$hotelierQuestionAnsweredByEnumValues;
  static HotelierQuestionAnsweredByEnum valueOf(String name) => _$hotelierQuestionAnsweredByEnumValueOf(name);
}

