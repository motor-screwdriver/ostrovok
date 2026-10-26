//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotelier_passport_readiness.g.dart';

/// Известных признаков из каталога (готовность данных отеля)
///
/// Properties:
/// * [known] 
/// * [total] 
@BuiltValue()
abstract class HotelierPassportReadiness implements Built<HotelierPassportReadiness, HotelierPassportReadinessBuilder> {
  @BuiltValueField(wireName: r'known')
  int get known;

  @BuiltValueField(wireName: r'total')
  int get total;

  HotelierPassportReadiness._();

  factory HotelierPassportReadiness([void updates(HotelierPassportReadinessBuilder b)]) = _$HotelierPassportReadiness;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelierPassportReadinessBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelierPassportReadiness> get serializer => _$HotelierPassportReadinessSerializer();
}

class _$HotelierPassportReadinessSerializer implements PrimitiveSerializer<HotelierPassportReadiness> {
  @override
  final Iterable<Type> types = const [HotelierPassportReadiness, _$HotelierPassportReadiness];

  @override
  final String wireName = r'HotelierPassportReadiness';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelierPassportReadiness object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'known';
    yield serializers.serialize(
      object.known,
      specifiedType: const FullType(int),
    );
    yield r'total';
    yield serializers.serialize(
      object.total,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelierPassportReadiness object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelierPassportReadinessBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'known':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.known = valueDes;
          break;
        case r'total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.total = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelierPassportReadiness deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelierPassportReadinessBuilder();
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

