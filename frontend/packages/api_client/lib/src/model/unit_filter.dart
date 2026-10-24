//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'unit_filter.g.dart';

/// UnitFilter
///
/// Properties:
/// * [floorFrom] - Не ниже этого этажа
/// * [floorTo] - Не выше этого этажа
/// * [sides] - Любая из сторон; пусто — любая
/// * [sourceText] 
@BuiltValue()
abstract class UnitFilter implements Built<UnitFilter, UnitFilterBuilder> {
  /// Не ниже этого этажа
  @BuiltValueField(wireName: r'floor_from')
  int? get floorFrom;

  /// Не выше этого этажа
  @BuiltValueField(wireName: r'floor_to')
  int? get floorTo;

  /// Любая из сторон; пусто — любая
  @BuiltValueField(wireName: r'sides')
  BuiltList<UnitFilterSidesEnum>? get sides;
  // enum sidesEnum {  N,  NE,  E,  SE,  S,  SW,  W,  NW,  };

  @BuiltValueField(wireName: r'source_text')
  String? get sourceText;

  UnitFilter._();

  factory UnitFilter([void updates(UnitFilterBuilder b)]) = _$UnitFilter;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(UnitFilterBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<UnitFilter> get serializer => _$UnitFilterSerializer();
}

class _$UnitFilterSerializer implements PrimitiveSerializer<UnitFilter> {
  @override
  final Iterable<Type> types = const [UnitFilter, _$UnitFilter];

  @override
  final String wireName = r'UnitFilter';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    UnitFilter object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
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
    if (object.sides != null) {
      yield r'sides';
      yield serializers.serialize(
        object.sides,
        specifiedType: const FullType(BuiltList, [FullType(UnitFilterSidesEnum)]),
      );
    }
    if (object.sourceText != null) {
      yield r'source_text';
      yield serializers.serialize(
        object.sourceText,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    UnitFilter object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required UnitFilterBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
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
        case r'sides':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(UnitFilterSidesEnum)]),
          ) as BuiltList<UnitFilterSidesEnum>;
          result.sides.replace(valueDes);
          break;
        case r'source_text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.sourceText = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  UnitFilter deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = UnitFilterBuilder();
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

class UnitFilterSidesEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'N')
  static const UnitFilterSidesEnum N = _$unitFilterSidesEnum_N;
  @BuiltValueEnumConst(wireName: r'NE')
  static const UnitFilterSidesEnum NE = _$unitFilterSidesEnum_NE;
  @BuiltValueEnumConst(wireName: r'E')
  static const UnitFilterSidesEnum E = _$unitFilterSidesEnum_E;
  @BuiltValueEnumConst(wireName: r'SE')
  static const UnitFilterSidesEnum SE = _$unitFilterSidesEnum_SE;
  @BuiltValueEnumConst(wireName: r'S')
  static const UnitFilterSidesEnum S = _$unitFilterSidesEnum_S;
  @BuiltValueEnumConst(wireName: r'SW')
  static const UnitFilterSidesEnum SW = _$unitFilterSidesEnum_SW;
  @BuiltValueEnumConst(wireName: r'W')
  static const UnitFilterSidesEnum W = _$unitFilterSidesEnum_W;
  @BuiltValueEnumConst(wireName: r'NW')
  static const UnitFilterSidesEnum NW = _$unitFilterSidesEnum_NW;

  static Serializer<UnitFilterSidesEnum> get serializer => _$unitFilterSidesEnumSerializer;

  const UnitFilterSidesEnum._(String name): super(name);

  static BuiltSet<UnitFilterSidesEnum> get values => _$unitFilterSidesEnumValues;
  static UnitFilterSidesEnum valueOf(String name) => _$unitFilterSidesEnumValueOf(name);
}

