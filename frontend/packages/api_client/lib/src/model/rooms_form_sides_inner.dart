//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'rooms_form_sides_inner.g.dart';

/// RoomsFormSidesInner
///
/// Properties:
/// * [facadeSide] 
/// * [rooms] - Номера диапазонами: «501–510, 601»; пусто — сторону не трогаем
@BuiltValue()
abstract class RoomsFormSidesInner implements Built<RoomsFormSidesInner, RoomsFormSidesInnerBuilder> {
  @BuiltValueField(wireName: r'facade_side')
  RoomsFormSidesInnerFacadeSideEnum get facadeSide;
  // enum facadeSideEnum {  N,  NE,  E,  SE,  S,  SW,  W,  NW,  };

  /// Номера диапазонами: «501–510, 601»; пусто — сторону не трогаем
  @BuiltValueField(wireName: r'rooms')
  String? get rooms;

  RoomsFormSidesInner._();

  factory RoomsFormSidesInner([void updates(RoomsFormSidesInnerBuilder b)]) = _$RoomsFormSidesInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomsFormSidesInnerBuilder b) => b
      ..rooms = '';

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomsFormSidesInner> get serializer => _$RoomsFormSidesInnerSerializer();
}

class _$RoomsFormSidesInnerSerializer implements PrimitiveSerializer<RoomsFormSidesInner> {
  @override
  final Iterable<Type> types = const [RoomsFormSidesInner, _$RoomsFormSidesInner];

  @override
  final String wireName = r'RoomsFormSidesInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomsFormSidesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'facade_side';
    yield serializers.serialize(
      object.facadeSide,
      specifiedType: const FullType(RoomsFormSidesInnerFacadeSideEnum),
    );
    if (object.rooms != null) {
      yield r'rooms';
      yield serializers.serialize(
        object.rooms,
        specifiedType: const FullType(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomsFormSidesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomsFormSidesInnerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'facade_side':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(RoomsFormSidesInnerFacadeSideEnum),
          ) as RoomsFormSidesInnerFacadeSideEnum;
          result.facadeSide = valueDes;
          break;
        case r'rooms':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.rooms = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomsFormSidesInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomsFormSidesInnerBuilder();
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

class RoomsFormSidesInnerFacadeSideEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'N')
  static const RoomsFormSidesInnerFacadeSideEnum N = _$roomsFormSidesInnerFacadeSideEnum_N;
  @BuiltValueEnumConst(wireName: r'NE')
  static const RoomsFormSidesInnerFacadeSideEnum NE = _$roomsFormSidesInnerFacadeSideEnum_NE;
  @BuiltValueEnumConst(wireName: r'E')
  static const RoomsFormSidesInnerFacadeSideEnum E = _$roomsFormSidesInnerFacadeSideEnum_E;
  @BuiltValueEnumConst(wireName: r'SE')
  static const RoomsFormSidesInnerFacadeSideEnum SE = _$roomsFormSidesInnerFacadeSideEnum_SE;
  @BuiltValueEnumConst(wireName: r'S')
  static const RoomsFormSidesInnerFacadeSideEnum S = _$roomsFormSidesInnerFacadeSideEnum_S;
  @BuiltValueEnumConst(wireName: r'SW')
  static const RoomsFormSidesInnerFacadeSideEnum SW = _$roomsFormSidesInnerFacadeSideEnum_SW;
  @BuiltValueEnumConst(wireName: r'W')
  static const RoomsFormSidesInnerFacadeSideEnum W = _$roomsFormSidesInnerFacadeSideEnum_W;
  @BuiltValueEnumConst(wireName: r'NW')
  static const RoomsFormSidesInnerFacadeSideEnum NW = _$roomsFormSidesInnerFacadeSideEnum_NW;

  static Serializer<RoomsFormSidesInnerFacadeSideEnum> get serializer => _$roomsFormSidesInnerFacadeSideEnumSerializer;

  const RoomsFormSidesInnerFacadeSideEnum._(String name): super(name);

  static BuiltSet<RoomsFormSidesInnerFacadeSideEnum> get values => _$roomsFormSidesInnerFacadeSideEnumValues;
  static RoomsFormSidesInnerFacadeSideEnum valueOf(String name) => _$roomsFormSidesInnerFacadeSideEnumValueOf(name);
}

