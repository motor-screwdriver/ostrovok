//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'system_status_components_inner.g.dart';

/// SystemStatusComponentsInner
///
/// Properties:
/// * [name] 
/// * [kind] 
/// * [status] 
/// * [message] 
@BuiltValue()
abstract class SystemStatusComponentsInner implements Built<SystemStatusComponentsInner, SystemStatusComponentsInnerBuilder> {
  @BuiltValueField(wireName: r'name')
  String get name;

  @BuiltValueField(wireName: r'kind')
  SystemStatusComponentsInnerKindEnum get kind;
  // enum kindEnum {  mcp,  source,  dependency,  };

  @BuiltValueField(wireName: r'status')
  SystemStatusComponentsInnerStatusEnum get status;
  // enum statusEnum {  ok,  degraded,  down,  };

  @BuiltValueField(wireName: r'message')
  String? get message;

  SystemStatusComponentsInner._();

  factory SystemStatusComponentsInner([void updates(SystemStatusComponentsInnerBuilder b)]) = _$SystemStatusComponentsInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SystemStatusComponentsInnerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SystemStatusComponentsInner> get serializer => _$SystemStatusComponentsInnerSerializer();
}

class _$SystemStatusComponentsInnerSerializer implements PrimitiveSerializer<SystemStatusComponentsInner> {
  @override
  final Iterable<Type> types = const [SystemStatusComponentsInner, _$SystemStatusComponentsInner];

  @override
  final String wireName = r'SystemStatusComponentsInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SystemStatusComponentsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'name';
    yield serializers.serialize(
      object.name,
      specifiedType: const FullType(String),
    );
    yield r'kind';
    yield serializers.serialize(
      object.kind,
      specifiedType: const FullType(SystemStatusComponentsInnerKindEnum),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(SystemStatusComponentsInnerStatusEnum),
    );
    if (object.message != null) {
      yield r'message';
      yield serializers.serialize(
        object.message,
        specifiedType: const FullType(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    SystemStatusComponentsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SystemStatusComponentsInnerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'name':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.name = valueDes;
          break;
        case r'kind':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SystemStatusComponentsInnerKindEnum),
          ) as SystemStatusComponentsInnerKindEnum;
          result.kind = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SystemStatusComponentsInnerStatusEnum),
          ) as SystemStatusComponentsInnerStatusEnum;
          result.status = valueDes;
          break;
        case r'message':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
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
  SystemStatusComponentsInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SystemStatusComponentsInnerBuilder();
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

class SystemStatusComponentsInnerKindEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'mcp')
  static const SystemStatusComponentsInnerKindEnum mcp = _$systemStatusComponentsInnerKindEnum_mcp;
  @BuiltValueEnumConst(wireName: r'source')
  static const SystemStatusComponentsInnerKindEnum source_ = _$systemStatusComponentsInnerKindEnum_source_;
  @BuiltValueEnumConst(wireName: r'dependency')
  static const SystemStatusComponentsInnerKindEnum dependency = _$systemStatusComponentsInnerKindEnum_dependency;

  static Serializer<SystemStatusComponentsInnerKindEnum> get serializer => _$systemStatusComponentsInnerKindEnumSerializer;

  const SystemStatusComponentsInnerKindEnum._(String name): super(name);

  static BuiltSet<SystemStatusComponentsInnerKindEnum> get values => _$systemStatusComponentsInnerKindEnumValues;
  static SystemStatusComponentsInnerKindEnum valueOf(String name) => _$systemStatusComponentsInnerKindEnumValueOf(name);
}

class SystemStatusComponentsInnerStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'ok')
  static const SystemStatusComponentsInnerStatusEnum ok = _$systemStatusComponentsInnerStatusEnum_ok;
  @BuiltValueEnumConst(wireName: r'degraded')
  static const SystemStatusComponentsInnerStatusEnum degraded = _$systemStatusComponentsInnerStatusEnum_degraded;
  @BuiltValueEnumConst(wireName: r'down')
  static const SystemStatusComponentsInnerStatusEnum down = _$systemStatusComponentsInnerStatusEnum_down;

  static Serializer<SystemStatusComponentsInnerStatusEnum> get serializer => _$systemStatusComponentsInnerStatusEnumSerializer;

  const SystemStatusComponentsInnerStatusEnum._(String name): super(name);

  static BuiltSet<SystemStatusComponentsInnerStatusEnum> get values => _$systemStatusComponentsInnerStatusEnumValues;
  static SystemStatusComponentsInnerStatusEnum valueOf(String name) => _$systemStatusComponentsInnerStatusEnumValueOf(name);
}

