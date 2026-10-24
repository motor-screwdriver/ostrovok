//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/hotel_summary.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotelier_hotel.g.dart';

/// HotelierHotel
///
/// Properties:
/// * [hotel] 
/// * [openQuestions] 
/// * [conflicts] 
@BuiltValue()
abstract class HotelierHotel implements Built<HotelierHotel, HotelierHotelBuilder> {
  @BuiltValueField(wireName: r'hotel')
  HotelSummary get hotel;

  @BuiltValueField(wireName: r'open_questions')
  int get openQuestions;

  @BuiltValueField(wireName: r'conflicts')
  int get conflicts;

  HotelierHotel._();

  factory HotelierHotel([void updates(HotelierHotelBuilder b)]) = _$HotelierHotel;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelierHotelBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelierHotel> get serializer => _$HotelierHotelSerializer();
}

class _$HotelierHotelSerializer implements PrimitiveSerializer<HotelierHotel> {
  @override
  final Iterable<Type> types = const [HotelierHotel, _$HotelierHotel];

  @override
  final String wireName = r'HotelierHotel';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelierHotel object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel';
    yield serializers.serialize(
      object.hotel,
      specifiedType: const FullType(HotelSummary),
    );
    yield r'open_questions';
    yield serializers.serialize(
      object.openQuestions,
      specifiedType: const FullType(int),
    );
    yield r'conflicts';
    yield serializers.serialize(
      object.conflicts,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelierHotel object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelierHotelBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'hotel':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelSummary),
          ) as HotelSummary;
          result.hotel.replace(valueDes);
          break;
        case r'open_questions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.openQuestions = valueDes;
          break;
        case r'conflicts':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.conflicts = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelierHotel deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelierHotelBuilder();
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

