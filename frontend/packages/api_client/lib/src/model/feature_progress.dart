//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/feature_spec.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_progress.g.dart';

/// FeatureProgress
///
/// Properties:
/// * [requestId] 
/// * [status] 
/// * [featureCode] 
/// * [spec] 
/// * [reason] - Почему отказано (rejected)
/// * [total] 
/// * [done] 
/// * [failed] 
/// * [coverage] 
@BuiltValue()
abstract class FeatureProgress implements Built<FeatureProgress, FeatureProgressBuilder> {
  @BuiltValueField(wireName: r'request_id')
  String get requestId;

  @BuiltValueField(wireName: r'status')
  FeatureProgressStatusEnum get status;
  // enum statusEnum {  creating,  computing,  ready,  rejected,  failed,  };

  @BuiltValueField(wireName: r'feature_code')
  String? get featureCode;

  @BuiltValueField(wireName: r'spec')
  FeatureSpec? get spec;

  /// Почему отказано (rejected)
  @BuiltValueField(wireName: r'reason')
  String? get reason;

  @BuiltValueField(wireName: r'total')
  int get total;

  @BuiltValueField(wireName: r'done')
  int get done;

  @BuiltValueField(wireName: r'failed')
  int get failed;

  @BuiltValueField(wireName: r'coverage')
  num? get coverage;

  FeatureProgress._();

  factory FeatureProgress([void updates(FeatureProgressBuilder b)]) = _$FeatureProgress;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureProgressBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureProgress> get serializer => _$FeatureProgressSerializer();
}

class _$FeatureProgressSerializer implements PrimitiveSerializer<FeatureProgress> {
  @override
  final Iterable<Type> types = const [FeatureProgress, _$FeatureProgress];

  @override
  final String wireName = r'FeatureProgress';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureProgress object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'request_id';
    yield serializers.serialize(
      object.requestId,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(FeatureProgressStatusEnum),
    );
    if (object.featureCode != null) {
      yield r'feature_code';
      yield serializers.serialize(
        object.featureCode,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.spec != null) {
      yield r'spec';
      yield serializers.serialize(
        object.spec,
        specifiedType: const FullType.nullable(FeatureSpec),
      );
    }
    if (object.reason != null) {
      yield r'reason';
      yield serializers.serialize(
        object.reason,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'total';
    yield serializers.serialize(
      object.total,
      specifiedType: const FullType(int),
    );
    yield r'done';
    yield serializers.serialize(
      object.done,
      specifiedType: const FullType(int),
    );
    yield r'failed';
    yield serializers.serialize(
      object.failed,
      specifiedType: const FullType(int),
    );
    if (object.coverage != null) {
      yield r'coverage';
      yield serializers.serialize(
        object.coverage,
        specifiedType: const FullType(num),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureProgress object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureProgressBuilder result,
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
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureProgressStatusEnum),
          ) as FeatureProgressStatusEnum;
          result.status = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.featureCode = valueDes;
          break;
        case r'spec':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(FeatureSpec),
          ) as FeatureSpec?;
          if (valueDes == null) continue;
          result.spec.replace(valueDes);
          break;
        case r'reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.reason = valueDes;
          break;
        case r'total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.total = valueDes;
          break;
        case r'done':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.done = valueDes;
          break;
        case r'failed':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.failed = valueDes;
          break;
        case r'coverage':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.coverage = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureProgress deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureProgressBuilder();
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

class FeatureProgressStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'creating')
  static const FeatureProgressStatusEnum creating = _$featureProgressStatusEnum_creating;
  @BuiltValueEnumConst(wireName: r'computing')
  static const FeatureProgressStatusEnum computing = _$featureProgressStatusEnum_computing;
  @BuiltValueEnumConst(wireName: r'ready')
  static const FeatureProgressStatusEnum ready = _$featureProgressStatusEnum_ready;
  @BuiltValueEnumConst(wireName: r'rejected')
  static const FeatureProgressStatusEnum rejected = _$featureProgressStatusEnum_rejected;
  @BuiltValueEnumConst(wireName: r'failed')
  static const FeatureProgressStatusEnum failed = _$featureProgressStatusEnum_failed;

  static Serializer<FeatureProgressStatusEnum> get serializer => _$featureProgressStatusEnumSerializer;

  const FeatureProgressStatusEnum._(String name): super(name);

  static BuiltSet<FeatureProgressStatusEnum> get values => _$featureProgressStatusEnumValues;
  static FeatureProgressStatusEnum valueOf(String name) => _$featureProgressStatusEnumValueOf(name);
}

