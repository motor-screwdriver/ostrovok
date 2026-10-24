//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'unit.g.dart';

/// Unit
///
/// Properties:
/// * [id] 
/// * [level] 
/// * [label] 
/// * [facadeSide] 
/// * [azimuthDeg] 
/// * [floorFrom] 
/// * [floorTo] 
@BuiltValue()
abstract class Unit implements Built<Unit, UnitBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'level')
  UnitLevelEnum get level;
  // enum levelEnum {  hotel,  facade,  floor_band,  room,  };

  @BuiltValueField(wireName: r'label')
  String get label;

  @BuiltValueField(wireName: r'facade_side')
  UnitFacadeSideEnum? get facadeSide;
  // enum facadeSideEnum {  N,  NE,  E,  SE,  S,  SW,  W,  NW,  ,  };

  @BuiltValueField(wireName: r'azimuth_deg')
  num? get azimuthDeg;

  @BuiltValueField(wireName: r'floor_from')
  int? get floorFrom;

  @BuiltValueField(wireName: r'floor_to')
  int? get floorTo;

  Unit._();

  factory Unit([void updates(UnitBuilder b)]) = _$Unit;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(UnitBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Unit> get serializer => _$UnitSerializer();
}

class _$UnitSerializer implements PrimitiveSerializer<Unit> {
  @override
  final Iterable<Type> types = const [Unit, _$Unit];

  @override
  final String wireName = r'Unit';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Unit object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'level';
    yield serializers.serialize(
      object.level,
      specifiedType: const FullType(UnitLevelEnum),
    );
    yield r'label';
    yield serializers.serialize(
      object.label,
      specifiedType: const FullType(String),
    );
    if (object.facadeSide != null) {
      yield r'facade_side';
      yield serializers.serialize(
        object.facadeSide,
        specifiedType: const FullType.nullable(UnitFacadeSideEnum),
      );
    }
    if (object.azimuthDeg != null) {
      yield r'azimuth_deg';
      yield serializers.serialize(
        object.azimuthDeg,
        specifiedType: const FullType.nullable(num),
      );
    }
    if (object.floorFrom != null) {
      yield r'floor_from';
      yield serializers.serialize(
        object.floorFrom,
        specifiedType: const FullType.nullable(int),
      );
    }
    if (object.floorTo != null) {
      yield r'floor_to';
      yield serializers.serialize(
        object.floorTo,
        specifiedType: const FullType.nullable(int),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    Unit object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required UnitBuilder result,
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
        case r'level':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(UnitLevelEnum),
          ) as UnitLevelEnum;
          result.level = valueDes;
          break;
        case r'label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.label = valueDes;
          break;
        case r'facade_side':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(UnitFacadeSideEnum),
          ) as UnitFacadeSideEnum?;
          if (valueDes == null) continue;
          result.facadeSide = valueDes;
          break;
        case r'azimuth_deg':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.azimuthDeg = valueDes;
          break;
        case r'floor_from':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.floorFrom = valueDes;
          break;
        case r'floor_to':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.floorTo = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Unit deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = UnitBuilder();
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

class UnitLevelEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'hotel')
  static const UnitLevelEnum hotel = _$unitLevelEnum_hotel;
  @BuiltValueEnumConst(wireName: r'facade')
  static const UnitLevelEnum facade = _$unitLevelEnum_facade;
  @BuiltValueEnumConst(wireName: r'floor_band')
  static const UnitLevelEnum floorBand = _$unitLevelEnum_floorBand;
  @BuiltValueEnumConst(wireName: r'room')
  static const UnitLevelEnum room = _$unitLevelEnum_room;

  static Serializer<UnitLevelEnum> get serializer => _$unitLevelEnumSerializer;

  const UnitLevelEnum._(String name): super(name);

  static BuiltSet<UnitLevelEnum> get values => _$unitLevelEnumValues;
  static UnitLevelEnum valueOf(String name) => _$unitLevelEnumValueOf(name);
}

class UnitFacadeSideEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'N')
  static const UnitFacadeSideEnum N = _$unitFacadeSideEnum_N;
  @BuiltValueEnumConst(wireName: r'NE')
  static const UnitFacadeSideEnum NE = _$unitFacadeSideEnum_NE;
  @BuiltValueEnumConst(wireName: r'E')
  static const UnitFacadeSideEnum E = _$unitFacadeSideEnum_E;
  @BuiltValueEnumConst(wireName: r'SE')
  static const UnitFacadeSideEnum SE = _$unitFacadeSideEnum_SE;
  @BuiltValueEnumConst(wireName: r'S')
  static const UnitFacadeSideEnum S = _$unitFacadeSideEnum_S;
  @BuiltValueEnumConst(wireName: r'SW')
  static const UnitFacadeSideEnum SW = _$unitFacadeSideEnum_SW;
  @BuiltValueEnumConst(wireName: r'W')
  static const UnitFacadeSideEnum W = _$unitFacadeSideEnum_W;
  @BuiltValueEnumConst(wireName: r'NW')
  static const UnitFacadeSideEnum NW = _$unitFacadeSideEnum_NW;

  static Serializer<UnitFacadeSideEnum> get serializer => _$unitFacadeSideEnumSerializer;

  const UnitFacadeSideEnum._(String name): super(name);

  static BuiltSet<UnitFacadeSideEnum> get values => _$unitFacadeSideEnumValues;
  static UnitFacadeSideEnum valueOf(String name) => _$unitFacadeSideEnumValueOf(name);
}

