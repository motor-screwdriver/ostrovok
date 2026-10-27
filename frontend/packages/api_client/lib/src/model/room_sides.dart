//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/room_sides_sides_inner.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'room_sides.g.dart';

/// RoomSides
///
/// Properties:
/// * [hotelId] 
/// * [sides] - Фасады здания по азимуту
@BuiltValue()
abstract class RoomSides implements Built<RoomSides, RoomSidesBuilder> {
  @BuiltValueField(wireName: r'hotel_id')
  String get hotelId;

  /// Фасады здания по азимуту
  @BuiltValueField(wireName: r'sides')
  BuiltList<RoomSidesSidesInner> get sides;

  RoomSides._();

  factory RoomSides([void updates(RoomSidesBuilder b)]) = _$RoomSides;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomSidesBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomSides> get serializer => _$RoomSidesSerializer();
}

class _$RoomSidesSerializer implements PrimitiveSerializer<RoomSides> {
  @override
  final Iterable<Type> types = const [RoomSides, _$RoomSides];

  @override
  final String wireName = r'RoomSides';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomSides object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel_id';
    yield serializers.serialize(
      object.hotelId,
      specifiedType: const FullType(String),
    );
    yield r'sides';
    yield serializers.serialize(
      object.sides,
      specifiedType: const FullType(BuiltList, [FullType(RoomSidesSidesInner)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomSides object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomSidesBuilder result,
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
        case r'sides':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(RoomSidesSidesInner)]),
          ) as BuiltList<RoomSidesSidesInner>;
          result.sides.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomSides deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomSidesBuilder();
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

