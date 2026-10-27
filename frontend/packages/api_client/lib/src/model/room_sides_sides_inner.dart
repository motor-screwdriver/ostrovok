//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'room_sides_sides_inner.g.dart';

/// RoomSidesSidesInner
///
/// Properties:
/// * [unitId] 
/// * [facadeSide] 
/// * [label] - «западный фасад»
/// * [azimuthDeg] 
/// * [rooms] - Последний ответ отельера (rooms_facing): «501–510»
/// * [roomsCount] - Сколько номеров этой стороны уже создано
@BuiltValue()
abstract class RoomSidesSidesInner implements Built<RoomSidesSidesInner, RoomSidesSidesInnerBuilder> {
  @BuiltValueField(wireName: r'unit_id')
  String get unitId;

  @BuiltValueField(wireName: r'facade_side')
  String get facadeSide;

  /// «западный фасад»
  @BuiltValueField(wireName: r'label')
  String get label;

  @BuiltValueField(wireName: r'azimuth_deg')
  num? get azimuthDeg;

  /// Последний ответ отельера (rooms_facing): «501–510»
  @BuiltValueField(wireName: r'rooms')
  String? get rooms;

  /// Сколько номеров этой стороны уже создано
  @BuiltValueField(wireName: r'rooms_count')
  int get roomsCount;

  RoomSidesSidesInner._();

  factory RoomSidesSidesInner([void updates(RoomSidesSidesInnerBuilder b)]) = _$RoomSidesSidesInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomSidesSidesInnerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomSidesSidesInner> get serializer => _$RoomSidesSidesInnerSerializer();
}

class _$RoomSidesSidesInnerSerializer implements PrimitiveSerializer<RoomSidesSidesInner> {
  @override
  final Iterable<Type> types = const [RoomSidesSidesInner, _$RoomSidesSidesInner];

  @override
  final String wireName = r'RoomSidesSidesInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomSidesSidesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'unit_id';
    yield serializers.serialize(
      object.unitId,
      specifiedType: const FullType(String),
    );
    yield r'facade_side';
    yield serializers.serialize(
      object.facadeSide,
      specifiedType: const FullType(String),
    );
    yield r'label';
    yield serializers.serialize(
      object.label,
      specifiedType: const FullType(String),
    );
    if (object.azimuthDeg != null) {
      yield r'azimuth_deg';
      yield serializers.serialize(
        object.azimuthDeg,
        specifiedType: const FullType.nullable(num),
      );
    }
    if (object.rooms != null) {
      yield r'rooms';
      yield serializers.serialize(
        object.rooms,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'rooms_count';
    yield serializers.serialize(
      object.roomsCount,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomSidesSidesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomSidesSidesInnerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitId = valueDes;
          break;
        case r'facade_side':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.facadeSide = valueDes;
          break;
        case r'label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.label = valueDes;
          break;
        case r'azimuth_deg':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.azimuthDeg = valueDes;
          break;
        case r'rooms':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.rooms = valueDes;
          break;
        case r'rooms_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.roomsCount = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomSidesSidesInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomSidesSidesInnerBuilder();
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

