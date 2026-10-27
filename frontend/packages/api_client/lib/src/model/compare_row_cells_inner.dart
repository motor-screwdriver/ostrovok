//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'compare_row_cells_inner.g.dart';

/// CompareRowCellsInner
///
/// Properties:
/// * [hotelId] 
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [details] 
/// * [status] 
/// * [confidence] 
/// * [unitLabel] 
/// * [unitsTotal] - Булев признак по нескольким юнитам: сколько юнитов всего
/// * [unitsPositive] - Из них со значением true («2 из 4 сторон»)
/// * [roomsTotal] - Булев признак у номеров отеля: сколько номеров известно
/// * [roomsPositive] - Номера со значением true диапазонами («501–510»)
@BuiltValue()
abstract class CompareRowCellsInner implements Built<CompareRowCellsInner, CompareRowCellsInnerBuilder> {
  @BuiltValueField(wireName: r'hotel_id')
  String get hotelId;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'details')
  BuiltMap<String, JsonObject?>? get details;

  @BuiltValueField(wireName: r'status')
  CompareRowCellsInnerStatusEnum get status;
  // enum statusEnum {  known,  unknown,  conflict,  stale,  };

  @BuiltValueField(wireName: r'confidence')
  num get confidence;

  @BuiltValueField(wireName: r'unit_label')
  String? get unitLabel;

  /// Булев признак по нескольким юнитам: сколько юнитов всего
  @BuiltValueField(wireName: r'units_total')
  int? get unitsTotal;

  /// Из них со значением true («2 из 4 сторон»)
  @BuiltValueField(wireName: r'units_positive')
  int? get unitsPositive;

  /// Булев признак у номеров отеля: сколько номеров известно
  @BuiltValueField(wireName: r'rooms_total')
  int? get roomsTotal;

  /// Номера со значением true диапазонами («501–510»)
  @BuiltValueField(wireName: r'rooms_positive')
  String? get roomsPositive;

  CompareRowCellsInner._();

  factory CompareRowCellsInner([void updates(CompareRowCellsInnerBuilder b)]) = _$CompareRowCellsInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(CompareRowCellsInnerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<CompareRowCellsInner> get serializer => _$CompareRowCellsInnerSerializer();
}

class _$CompareRowCellsInnerSerializer implements PrimitiveSerializer<CompareRowCellsInner> {
  @override
  final Iterable<Type> types = const [CompareRowCellsInner, _$CompareRowCellsInner];

  @override
  final String wireName = r'CompareRowCellsInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    CompareRowCellsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel_id';
    yield serializers.serialize(
      object.hotelId,
      specifiedType: const FullType(String),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.details != null) {
      yield r'details';
      yield serializers.serialize(
        object.details,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(CompareRowCellsInnerStatusEnum),
    );
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    if (object.unitLabel != null) {
      yield r'unit_label';
      yield serializers.serialize(
        object.unitLabel,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.unitsTotal != null) {
      yield r'units_total';
      yield serializers.serialize(
        object.unitsTotal,
        specifiedType: const FullType(int),
      );
    }
    if (object.unitsPositive != null) {
      yield r'units_positive';
      yield serializers.serialize(
        object.unitsPositive,
        specifiedType: const FullType(int),
      );
    }
    if (object.roomsTotal != null) {
      yield r'rooms_total';
      yield serializers.serialize(
        object.roomsTotal,
        specifiedType: const FullType(int),
      );
    }
    if (object.roomsPositive != null) {
      yield r'rooms_positive';
      yield serializers.serialize(
        object.roomsPositive,
        specifiedType: const FullType(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    CompareRowCellsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required CompareRowCellsInnerBuilder result,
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
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'details':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.details.replace(valueDes);
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(CompareRowCellsInnerStatusEnum),
          ) as CompareRowCellsInnerStatusEnum;
          result.status = valueDes;
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'unit_label':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.unitLabel = valueDes;
          break;
        case r'units_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.unitsTotal = valueDes;
          break;
        case r'units_positive':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.unitsPositive = valueDes;
          break;
        case r'rooms_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.roomsTotal = valueDes;
          break;
        case r'rooms_positive':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.roomsPositive = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  CompareRowCellsInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = CompareRowCellsInnerBuilder();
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

class CompareRowCellsInnerStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'known')
  static const CompareRowCellsInnerStatusEnum known = _$compareRowCellsInnerStatusEnum_known;
  @BuiltValueEnumConst(wireName: r'unknown')
  static const CompareRowCellsInnerStatusEnum unknown = _$compareRowCellsInnerStatusEnum_unknown;
  @BuiltValueEnumConst(wireName: r'conflict')
  static const CompareRowCellsInnerStatusEnum conflict = _$compareRowCellsInnerStatusEnum_conflict;
  @BuiltValueEnumConst(wireName: r'stale')
  static const CompareRowCellsInnerStatusEnum stale = _$compareRowCellsInnerStatusEnum_stale;

  static Serializer<CompareRowCellsInnerStatusEnum> get serializer => _$compareRowCellsInnerStatusEnumSerializer;

  const CompareRowCellsInnerStatusEnum._(String name): super(name);

  static BuiltSet<CompareRowCellsInnerStatusEnum> get values => _$compareRowCellsInnerStatusEnumValues;
  static CompareRowCellsInnerStatusEnum valueOf(String name) => _$compareRowCellsInnerStatusEnumValueOf(name);
}

