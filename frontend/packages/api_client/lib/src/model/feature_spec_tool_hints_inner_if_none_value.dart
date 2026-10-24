//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'dart:core';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';
import 'package:one_of/any_of.dart';

part 'feature_spec_tool_hints_inner_if_none_value.g.dart';

/// Значение вместо null, напр. радиус поиска в метрах
@BuiltValue()
abstract class FeatureSpecToolHintsInnerIfNoneValue implements Built<FeatureSpecToolHintsInnerIfNoneValue, FeatureSpecToolHintsInnerIfNoneValueBuilder> {
  /// Any Of [String], [bool], [int], [num]
  AnyOf get anyOf;

  FeatureSpecToolHintsInnerIfNoneValue._();

  factory FeatureSpecToolHintsInnerIfNoneValue([void updates(FeatureSpecToolHintsInnerIfNoneValueBuilder b)]) = _$FeatureSpecToolHintsInnerIfNoneValue;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecToolHintsInnerIfNoneValueBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecToolHintsInnerIfNoneValue> get serializer => _$FeatureSpecToolHintsInnerIfNoneValueSerializer();
}

class _$FeatureSpecToolHintsInnerIfNoneValueSerializer implements PrimitiveSerializer<FeatureSpecToolHintsInnerIfNoneValue> {
  @override
  final Iterable<Type> types = const [FeatureSpecToolHintsInnerIfNoneValue, _$FeatureSpecToolHintsInnerIfNoneValue];

  @override
  final String wireName = r'FeatureSpecToolHintsInnerIfNoneValue';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecToolHintsInnerIfNoneValue object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecToolHintsInnerIfNoneValue object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final anyOf = object.anyOf;
    return serializers.serialize(anyOf, specifiedType: FullType(AnyOf, anyOf.valueTypes.map((type) => FullType(type)).toList()))!;
  }

  @override
  FeatureSpecToolHintsInnerIfNoneValue deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecToolHintsInnerIfNoneValueBuilder();
    Object? anyOfDataSrc;
    final targetType = const FullType(AnyOf, [FullType(bool), FullType(int), FullType(num), FullType(String), ]);
    anyOfDataSrc = serialized;
    result.anyOf = serializers.deserialize(anyOfDataSrc, specifiedType: targetType) as AnyOf;
    return result.build();
  }
}

