//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'room_request_wishes_inner.g.dart';

/// RoomRequestWishesInner
///
/// Properties:
/// * [featureCode] 
/// * [title] 
/// * [fromFloor] 
@BuiltValue()
abstract class RoomRequestWishesInner implements Built<RoomRequestWishesInner, RoomRequestWishesInnerBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'from_floor')
  int? get fromFloor;

  RoomRequestWishesInner._();

  factory RoomRequestWishesInner([void updates(RoomRequestWishesInnerBuilder b)]) = _$RoomRequestWishesInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomRequestWishesInnerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomRequestWishesInner> get serializer => _$RoomRequestWishesInnerSerializer();
}

class _$RoomRequestWishesInnerSerializer implements PrimitiveSerializer<RoomRequestWishesInner> {
  @override
  final Iterable<Type> types = const [RoomRequestWishesInner, _$RoomRequestWishesInner];

  @override
  final String wireName = r'RoomRequestWishesInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomRequestWishesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    if (object.fromFloor != null) {
      yield r'from_floor';
      yield serializers.serialize(
        object.fromFloor,
        specifiedType: const FullType.nullable(int),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomRequestWishesInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomRequestWishesInnerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'from_floor':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.fromFloor = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomRequestWishesInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomRequestWishesInnerBuilder();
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

