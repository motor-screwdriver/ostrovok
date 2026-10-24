//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/feature_spec_tool_hints_inner_if_none_value.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec_tool_hints_inner_if_none.g.dart';

/// Замена null из value_path при успешном ответе инструмента
///
/// Properties:
/// * [value] 
/// * [details] - Доп. details, напр. {beyond_radius: true}
@BuiltValue()
abstract class FeatureSpecToolHintsInnerIfNone implements Built<FeatureSpecToolHintsInnerIfNone, FeatureSpecToolHintsInnerIfNoneBuilder> {
  @BuiltValueField(wireName: r'value')
  FeatureSpecToolHintsInnerIfNoneValue get value;

  /// Доп. details, напр. {beyond_radius: true}
  @BuiltValueField(wireName: r'details')
  BuiltMap<String, JsonObject?>? get details;

  FeatureSpecToolHintsInnerIfNone._();

  factory FeatureSpecToolHintsInnerIfNone([void updates(FeatureSpecToolHintsInnerIfNoneBuilder b)]) = _$FeatureSpecToolHintsInnerIfNone;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecToolHintsInnerIfNoneBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecToolHintsInnerIfNone> get serializer => _$FeatureSpecToolHintsInnerIfNoneSerializer();
}

class _$FeatureSpecToolHintsInnerIfNoneSerializer implements PrimitiveSerializer<FeatureSpecToolHintsInnerIfNone> {
  @override
  final Iterable<Type> types = const [FeatureSpecToolHintsInnerIfNone, _$FeatureSpecToolHintsInnerIfNone];

  @override
  final String wireName = r'FeatureSpecToolHintsInnerIfNone';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecToolHintsInnerIfNone object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'value';
    yield serializers.serialize(
      object.value,
      specifiedType: const FullType(FeatureSpecToolHintsInnerIfNoneValue),
    );
    if (object.details != null) {
      yield r'details';
      yield serializers.serialize(
        object.details,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecToolHintsInnerIfNone object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecToolHintsInnerIfNoneBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecToolHintsInnerIfNoneValue),
          ) as FeatureSpecToolHintsInnerIfNoneValue;
          result.value.replace(valueDes);
          break;
        case r'details':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.details.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpecToolHintsInnerIfNone deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecToolHintsInnerIfNoneBuilder();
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

