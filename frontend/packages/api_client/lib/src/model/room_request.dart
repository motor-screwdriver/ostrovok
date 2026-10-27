//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/room_request_wishes_inner.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'room_request.g.dart';

/// RoomRequest
///
/// Properties:
/// * [available] - false — ни одна сторона не подтверждает пожелания
/// * [side] 
/// * [azimuthDeg] 
/// * [minFloor] - Этаж не ниже (0 — первый); null — этаж не важен
/// * [wishes] 
/// * [missing] - Запрошенные признаки, которых у этой стороны нет или они не подтверждены
/// * [texts] - Просьба на ресепшен: en, es, ru
@BuiltValue()
abstract class RoomRequest implements Built<RoomRequest, RoomRequestBuilder> {
  /// false — ни одна сторона не подтверждает пожелания
  @BuiltValueField(wireName: r'available')
  bool get available;

  @BuiltValueField(wireName: r'side')
  RoomRequestSideEnum? get side;
  // enum sideEnum {  N,  NE,  E,  SE,  S,  SW,  W,  NW,  ,  };

  @BuiltValueField(wireName: r'azimuth_deg')
  num? get azimuthDeg;

  /// Этаж не ниже (0 — первый); null — этаж не важен
  @BuiltValueField(wireName: r'min_floor')
  int? get minFloor;

  @BuiltValueField(wireName: r'wishes')
  BuiltList<RoomRequestWishesInner> get wishes;

  /// Запрошенные признаки, которых у этой стороны нет или они не подтверждены
  @BuiltValueField(wireName: r'missing')
  BuiltList<String> get missing;

  /// Просьба на ресепшен: en, es, ru
  @BuiltValueField(wireName: r'texts')
  BuiltMap<String, String> get texts;

  RoomRequest._();

  factory RoomRequest([void updates(RoomRequestBuilder b)]) = _$RoomRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomRequest> get serializer => _$RoomRequestSerializer();
}

class _$RoomRequestSerializer implements PrimitiveSerializer<RoomRequest> {
  @override
  final Iterable<Type> types = const [RoomRequest, _$RoomRequest];

  @override
  final String wireName = r'RoomRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'available';
    yield serializers.serialize(
      object.available,
      specifiedType: const FullType(bool),
    );
    yield r'side';
    yield object.side == null ? null : serializers.serialize(
      object.side,
      specifiedType: const FullType.nullable(RoomRequestSideEnum),
    );
    yield r'azimuth_deg';
    yield object.azimuthDeg == null ? null : serializers.serialize(
      object.azimuthDeg,
      specifiedType: const FullType.nullable(num),
    );
    yield r'min_floor';
    yield object.minFloor == null ? null : serializers.serialize(
      object.minFloor,
      specifiedType: const FullType.nullable(int),
    );
    yield r'wishes';
    yield serializers.serialize(
      object.wishes,
      specifiedType: const FullType(BuiltList, [FullType(RoomRequestWishesInner)]),
    );
    yield r'missing';
    yield serializers.serialize(
      object.missing,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    yield r'texts';
    yield serializers.serialize(
      object.texts,
      specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'available':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.available = valueDes;
          break;
        case r'side':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(RoomRequestSideEnum),
          ) as RoomRequestSideEnum?;
          if (valueDes == null) continue;
          result.side = valueDes;
          break;
        case r'azimuth_deg':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.azimuthDeg = valueDes;
          break;
        case r'min_floor':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.minFloor = valueDes;
          break;
        case r'wishes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(RoomRequestWishesInner)]),
          ) as BuiltList<RoomRequestWishesInner>;
          result.wishes.replace(valueDes);
          break;
        case r'missing':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.missing.replace(valueDes);
          break;
        case r'texts':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
          ) as BuiltMap<String, String>;
          result.texts.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomRequestBuilder();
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

class RoomRequestSideEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'N')
  static const RoomRequestSideEnum N = _$roomRequestSideEnum_N;
  @BuiltValueEnumConst(wireName: r'NE')
  static const RoomRequestSideEnum NE = _$roomRequestSideEnum_NE;
  @BuiltValueEnumConst(wireName: r'E')
  static const RoomRequestSideEnum E = _$roomRequestSideEnum_E;
  @BuiltValueEnumConst(wireName: r'SE')
  static const RoomRequestSideEnum SE = _$roomRequestSideEnum_SE;
  @BuiltValueEnumConst(wireName: r'S')
  static const RoomRequestSideEnum S = _$roomRequestSideEnum_S;
  @BuiltValueEnumConst(wireName: r'SW')
  static const RoomRequestSideEnum SW = _$roomRequestSideEnum_SW;
  @BuiltValueEnumConst(wireName: r'W')
  static const RoomRequestSideEnum W = _$roomRequestSideEnum_W;
  @BuiltValueEnumConst(wireName: r'NW')
  static const RoomRequestSideEnum NW = _$roomRequestSideEnum_NW;

  static Serializer<RoomRequestSideEnum> get serializer => _$roomRequestSideEnumSerializer;

  const RoomRequestSideEnum._(String name): super(name);

  static BuiltSet<RoomRequestSideEnum> get values => _$roomRequestSideEnumValues;
  static RoomRequestSideEnum valueOf(String name) => _$roomRequestSideEnumValueOf(name);
}

