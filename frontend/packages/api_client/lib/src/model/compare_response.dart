//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/hotel_summary.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/compare_row.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'compare_response.g.dart';

/// CompareResponse
///
/// Properties:
/// * [hotels] 
/// * [rows] 
@BuiltValue()
abstract class CompareResponse implements Built<CompareResponse, CompareResponseBuilder> {
  @BuiltValueField(wireName: r'hotels')
  BuiltList<HotelSummary> get hotels;

  @BuiltValueField(wireName: r'rows')
  BuiltList<CompareRow> get rows;

  CompareResponse._();

  factory CompareResponse([void updates(CompareResponseBuilder b)]) = _$CompareResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(CompareResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<CompareResponse> get serializer => _$CompareResponseSerializer();
}

class _$CompareResponseSerializer implements PrimitiveSerializer<CompareResponse> {
  @override
  final Iterable<Type> types = const [CompareResponse, _$CompareResponse];

  @override
  final String wireName = r'CompareResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    CompareResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotels';
    yield serializers.serialize(
      object.hotels,
      specifiedType: const FullType(BuiltList, [FullType(HotelSummary)]),
    );
    yield r'rows';
    yield serializers.serialize(
      object.rows,
      specifiedType: const FullType(BuiltList, [FullType(CompareRow)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    CompareResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required CompareResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'hotels':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(HotelSummary)]),
          ) as BuiltList<HotelSummary>;
          result.hotels.replace(valueDes);
          break;
        case r'rows':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(CompareRow)]),
          ) as BuiltList<CompareRow>;
          result.rows.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  CompareResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = CompareResponseBuilder();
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

