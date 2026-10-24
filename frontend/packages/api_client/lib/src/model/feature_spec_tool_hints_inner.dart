//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/feature_spec_tool_hints_inner_if_none.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec_tool_hints_inner.g.dart';

/// FeatureSpecToolHintsInner
///
/// Properties:
/// * [tool] - server.tool из contracts/mcp-tools.yaml, напр. geo.nearest
/// * [args] - Параметры; {unit_id}, {hotel_id} подставляются
/// * [valuePath] - Путь к скаляру в ответе, напр. result.distance_m
/// * [detailsPaths] - Поля details из ответа
/// * [transform] - Имя детерминированного преобразования, напр. lte:500
/// * [ifNone] 
/// * [note] 
@BuiltValue()
abstract class FeatureSpecToolHintsInner implements Built<FeatureSpecToolHintsInner, FeatureSpecToolHintsInnerBuilder> {
  /// server.tool из contracts/mcp-tools.yaml, напр. geo.nearest
  @BuiltValueField(wireName: r'tool')
  String get tool;

  /// Параметры; {unit_id}, {hotel_id} подставляются
  @BuiltValueField(wireName: r'args')
  BuiltMap<String, JsonObject?>? get args;

  /// Путь к скаляру в ответе, напр. result.distance_m
  @BuiltValueField(wireName: r'value_path')
  String get valuePath;

  /// Поля details из ответа
  @BuiltValueField(wireName: r'details_paths')
  BuiltMap<String, String>? get detailsPaths;

  /// Имя детерминированного преобразования, напр. lte:500
  @BuiltValueField(wireName: r'transform')
  String? get transform;

  @BuiltValueField(wireName: r'if_none')
  FeatureSpecToolHintsInnerIfNone? get ifNone;

  @BuiltValueField(wireName: r'note')
  String? get note;

  FeatureSpecToolHintsInner._();

  factory FeatureSpecToolHintsInner([void updates(FeatureSpecToolHintsInnerBuilder b)]) = _$FeatureSpecToolHintsInner;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecToolHintsInnerBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecToolHintsInner> get serializer => _$FeatureSpecToolHintsInnerSerializer();
}

class _$FeatureSpecToolHintsInnerSerializer implements PrimitiveSerializer<FeatureSpecToolHintsInner> {
  @override
  final Iterable<Type> types = const [FeatureSpecToolHintsInner, _$FeatureSpecToolHintsInner];

  @override
  final String wireName = r'FeatureSpecToolHintsInner';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecToolHintsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'tool';
    yield serializers.serialize(
      object.tool,
      specifiedType: const FullType(String),
    );
    if (object.args != null) {
      yield r'args';
      yield serializers.serialize(
        object.args,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    yield r'value_path';
    yield serializers.serialize(
      object.valuePath,
      specifiedType: const FullType(String),
    );
    if (object.detailsPaths != null) {
      yield r'details_paths';
      yield serializers.serialize(
        object.detailsPaths,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
      );
    }
    if (object.transform != null) {
      yield r'transform';
      yield serializers.serialize(
        object.transform,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.ifNone != null) {
      yield r'if_none';
      yield serializers.serialize(
        object.ifNone,
        specifiedType: const FullType.nullable(FeatureSpecToolHintsInnerIfNone),
      );
    }
    if (object.note != null) {
      yield r'note';
      yield serializers.serialize(
        object.note,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecToolHintsInner object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecToolHintsInnerBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'tool':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.tool = valueDes;
          break;
        case r'args':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.args.replace(valueDes);
          break;
        case r'value_path':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.valuePath = valueDes;
          break;
        case r'details_paths':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
          ) as BuiltMap<String, String>;
          result.detailsPaths.replace(valueDes);
          break;
        case r'transform':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.transform = valueDes;
          break;
        case r'if_none':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(FeatureSpecToolHintsInnerIfNone),
          ) as FeatureSpecToolHintsInnerIfNone?;
          if (valueDes == null) continue;
          result.ifNone.replace(valueDes);
          break;
        case r'note':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.note = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpecToolHintsInner deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecToolHintsInnerBuilder();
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

