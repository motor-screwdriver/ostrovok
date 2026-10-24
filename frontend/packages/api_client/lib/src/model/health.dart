//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'health.g.dart';

/// Health
///
/// Properties:
/// * [status] 
/// * [deps] 
@BuiltValue()
abstract class Health implements Built<Health, HealthBuilder> {
  @BuiltValueField(wireName: r'status')
  HealthStatusEnum get status;
  // enum statusEnum {  ok,  degraded,  down,  };

  @BuiltValueField(wireName: r'deps')
  BuiltMap<String, HealthDepsEnum> get deps;
  // enum depsEnum {  ok,  down,  disabled,  };

  Health._();

  factory Health([void updates(HealthBuilder b)]) = _$Health;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HealthBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Health> get serializer => _$HealthSerializer();
}

class _$HealthSerializer implements PrimitiveSerializer<Health> {
  @override
  final Iterable<Type> types = const [Health, _$Health];

  @override
  final String wireName = r'Health';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Health object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(HealthStatusEnum),
    );
    yield r'deps';
    yield serializers.serialize(
      object.deps,
      specifiedType: const FullType(BuiltMap, [FullType(String), FullType(HealthDepsEnum)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    Health object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HealthBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HealthStatusEnum),
          ) as HealthStatusEnum;
          result.status = valueDes;
          break;
        case r'deps':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType(HealthDepsEnum)]),
          ) as BuiltMap<String, HealthDepsEnum>;
          result.deps.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Health deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HealthBuilder();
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

class HealthStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'ok')
  static const HealthStatusEnum ok = _$healthStatusEnum_ok;
  @BuiltValueEnumConst(wireName: r'degraded')
  static const HealthStatusEnum degraded = _$healthStatusEnum_degraded;
  @BuiltValueEnumConst(wireName: r'down')
  static const HealthStatusEnum down = _$healthStatusEnum_down;

  static Serializer<HealthStatusEnum> get serializer => _$healthStatusEnumSerializer;

  const HealthStatusEnum._(String name): super(name);

  static BuiltSet<HealthStatusEnum> get values => _$healthStatusEnumValues;
  static HealthStatusEnum valueOf(String name) => _$healthStatusEnumValueOf(name);
}

class HealthDepsEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'ok')
  static const HealthDepsEnum ok = _$healthDepsEnum_ok;
  @BuiltValueEnumConst(wireName: r'down')
  static const HealthDepsEnum down = _$healthDepsEnum_down;
  @BuiltValueEnumConst(wireName: r'disabled')
  static const HealthDepsEnum disabled = _$healthDepsEnum_disabled;

  static Serializer<HealthDepsEnum> get serializer => _$healthDepsEnumSerializer;

  const HealthDepsEnum._(String name): super(name);

  static BuiltSet<HealthDepsEnum> get values => _$healthDepsEnumValues;
  static HealthDepsEnum valueOf(String name) => _$healthDepsEnumValueOf(name);
}

