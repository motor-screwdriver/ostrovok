//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/system_status_components_inner.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'system_status.g.dart';

/// SystemStatus
///
/// Properties:
/// * [llmMode] 
/// * [components] 
/// * [generatedAt] 
@BuiltValue()
abstract class SystemStatus implements Built<SystemStatus, SystemStatusBuilder> {
  @BuiltValueField(wireName: r'llm_mode')
  SystemStatusLlmModeEnum get llmMode;
  // enum llmModeEnum {  live,  record,  replay,  };

  @BuiltValueField(wireName: r'components')
  BuiltList<SystemStatusComponentsInner> get components;

  @BuiltValueField(wireName: r'generated_at')
  DateTime get generatedAt;

  SystemStatus._();

  factory SystemStatus([void updates(SystemStatusBuilder b)]) = _$SystemStatus;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SystemStatusBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SystemStatus> get serializer => _$SystemStatusSerializer();
}

class _$SystemStatusSerializer implements PrimitiveSerializer<SystemStatus> {
  @override
  final Iterable<Type> types = const [SystemStatus, _$SystemStatus];

  @override
  final String wireName = r'SystemStatus';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SystemStatus object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'llm_mode';
    yield serializers.serialize(
      object.llmMode,
      specifiedType: const FullType(SystemStatusLlmModeEnum),
    );
    yield r'components';
    yield serializers.serialize(
      object.components,
      specifiedType: const FullType(BuiltList, [FullType(SystemStatusComponentsInner)]),
    );
    yield r'generated_at';
    yield serializers.serialize(
      object.generatedAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    SystemStatus object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SystemStatusBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'llm_mode':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SystemStatusLlmModeEnum),
          ) as SystemStatusLlmModeEnum;
          result.llmMode = valueDes;
          break;
        case r'components':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(SystemStatusComponentsInner)]),
          ) as BuiltList<SystemStatusComponentsInner>;
          result.components.replace(valueDes);
          break;
        case r'generated_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.generatedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SystemStatus deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SystemStatusBuilder();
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

class SystemStatusLlmModeEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'live')
  static const SystemStatusLlmModeEnum live = _$systemStatusLlmModeEnum_live;
  @BuiltValueEnumConst(wireName: r'record')
  static const SystemStatusLlmModeEnum record = _$systemStatusLlmModeEnum_record;
  @BuiltValueEnumConst(wireName: r'replay')
  static const SystemStatusLlmModeEnum replay = _$systemStatusLlmModeEnum_replay;

  static Serializer<SystemStatusLlmModeEnum> get serializer => _$systemStatusLlmModeEnumSerializer;

  const SystemStatusLlmModeEnum._(String name): super(name);

  static BuiltSet<SystemStatusLlmModeEnum> get values => _$systemStatusLlmModeEnumValues;
  static SystemStatusLlmModeEnum valueOf(String name) => _$systemStatusLlmModeEnumValueOf(name);
}

