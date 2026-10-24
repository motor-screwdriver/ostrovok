//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'new_feature_accepted.g.dart';

/// NewFeatureAccepted
///
/// Properties:
/// * [requestId] 
/// * [reused] 
/// * [featureCode] 
@BuiltValue()
abstract class NewFeatureAccepted implements Built<NewFeatureAccepted, NewFeatureAcceptedBuilder> {
  @BuiltValueField(wireName: r'request_id')
  String get requestId;

  @BuiltValueField(wireName: r'reused')
  bool get reused;

  @BuiltValueField(wireName: r'feature_code')
  String? get featureCode;

  NewFeatureAccepted._();

  factory NewFeatureAccepted([void updates(NewFeatureAcceptedBuilder b)]) = _$NewFeatureAccepted;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(NewFeatureAcceptedBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<NewFeatureAccepted> get serializer => _$NewFeatureAcceptedSerializer();
}

class _$NewFeatureAcceptedSerializer implements PrimitiveSerializer<NewFeatureAccepted> {
  @override
  final Iterable<Type> types = const [NewFeatureAccepted, _$NewFeatureAccepted];

  @override
  final String wireName = r'NewFeatureAccepted';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    NewFeatureAccepted object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'request_id';
    yield serializers.serialize(
      object.requestId,
      specifiedType: const FullType(String),
    );
    yield r'reused';
    yield serializers.serialize(
      object.reused,
      specifiedType: const FullType(bool),
    );
    if (object.featureCode != null) {
      yield r'feature_code';
      yield serializers.serialize(
        object.featureCode,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    NewFeatureAccepted object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required NewFeatureAcceptedBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'request_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.requestId = valueDes;
          break;
        case r'reused':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.reused = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.featureCode = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  NewFeatureAccepted deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = NewFeatureAcceptedBuilder();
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

