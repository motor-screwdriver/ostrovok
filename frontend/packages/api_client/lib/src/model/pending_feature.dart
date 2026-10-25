//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'pending_feature.g.dart';

/// PendingFeature
///
/// Properties:
/// * [text] - Нераспознанная часть запроса
/// * [requestId] 
/// * [featureCode] 
/// * [status] 
/// * [message] 
@BuiltValue()
abstract class PendingFeature implements Built<PendingFeature, PendingFeatureBuilder> {
  /// Нераспознанная часть запроса
  @BuiltValueField(wireName: r'text')
  String get text;

  @BuiltValueField(wireName: r'request_id')
  String? get requestId;

  @BuiltValueField(wireName: r'feature_code')
  String? get featureCode;

  @BuiltValueField(wireName: r'status')
  PendingFeatureStatusEnum get status;
  // enum statusEnum {  proposed,  creating,  computing,  ready,  rejected,  failed,  };

  @BuiltValueField(wireName: r'message')
  String? get message;

  PendingFeature._();

  factory PendingFeature([void updates(PendingFeatureBuilder b)]) = _$PendingFeature;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(PendingFeatureBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<PendingFeature> get serializer => _$PendingFeatureSerializer();
}

class _$PendingFeatureSerializer implements PrimitiveSerializer<PendingFeature> {
  @override
  final Iterable<Type> types = const [PendingFeature, _$PendingFeature];

  @override
  final String wireName = r'PendingFeature';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    PendingFeature object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
    if (object.requestId != null) {
      yield r'request_id';
      yield serializers.serialize(
        object.requestId,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.featureCode != null) {
      yield r'feature_code';
      yield serializers.serialize(
        object.featureCode,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(PendingFeatureStatusEnum),
    );
    if (object.message != null) {
      yield r'message';
      yield serializers.serialize(
        object.message,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    PendingFeature object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required PendingFeatureBuilder result,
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
        case r'request_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.requestId = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.featureCode = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(PendingFeatureStatusEnum),
          ) as PendingFeatureStatusEnum;
          result.status = valueDes;
          break;
        case r'message':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.message = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  PendingFeature deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = PendingFeatureBuilder();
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

class PendingFeatureStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'proposed')
  static const PendingFeatureStatusEnum proposed = _$pendingFeatureStatusEnum_proposed;
  @BuiltValueEnumConst(wireName: r'creating')
  static const PendingFeatureStatusEnum creating = _$pendingFeatureStatusEnum_creating;
  @BuiltValueEnumConst(wireName: r'computing')
  static const PendingFeatureStatusEnum computing = _$pendingFeatureStatusEnum_computing;
  @BuiltValueEnumConst(wireName: r'ready')
  static const PendingFeatureStatusEnum ready = _$pendingFeatureStatusEnum_ready;
  @BuiltValueEnumConst(wireName: r'rejected')
  static const PendingFeatureStatusEnum rejected = _$pendingFeatureStatusEnum_rejected;
  @BuiltValueEnumConst(wireName: r'failed')
  static const PendingFeatureStatusEnum failed = _$pendingFeatureStatusEnum_failed;

  static Serializer<PendingFeatureStatusEnum> get serializer => _$pendingFeatureStatusEnumSerializer;

  const PendingFeatureStatusEnum._(String name): super(name);

  static BuiltSet<PendingFeatureStatusEnum> get values => _$pendingFeatureStatusEnumValues;
  static PendingFeatureStatusEnum valueOf(String name) => _$pendingFeatureStatusEnumValueOf(name);
}

