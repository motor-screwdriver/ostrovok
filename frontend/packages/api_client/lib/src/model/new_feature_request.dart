//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'new_feature_request.g.dart';

/// NewFeatureRequest
///
/// Properties:
/// * [text] 
/// * [hotelIds] - Ограничить исследование выбранными отелями
@BuiltValue()
abstract class NewFeatureRequest implements Built<NewFeatureRequest, NewFeatureRequestBuilder> {
  @BuiltValueField(wireName: r'text')
  String get text;

  /// Ограничить исследование выбранными отелями
  @BuiltValueField(wireName: r'hotel_ids')
  BuiltList<String>? get hotelIds;

  NewFeatureRequest._();

  factory NewFeatureRequest([void updates(NewFeatureRequestBuilder b)]) = _$NewFeatureRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(NewFeatureRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<NewFeatureRequest> get serializer => _$NewFeatureRequestSerializer();
}

class _$NewFeatureRequestSerializer implements PrimitiveSerializer<NewFeatureRequest> {
  @override
  final Iterable<Type> types = const [NewFeatureRequest, _$NewFeatureRequest];

  @override
  final String wireName = r'NewFeatureRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    NewFeatureRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
    if (object.hotelIds != null) {
      yield r'hotel_ids';
      yield serializers.serialize(
        object.hotelIds,
        specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    NewFeatureRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required NewFeatureRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.text = valueDes;
          break;
        case r'hotel_ids':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
          ) as BuiltList<String>?;
          if (valueDes == null) continue;
          result.hotelIds.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  NewFeatureRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = NewFeatureRequestBuilder();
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

