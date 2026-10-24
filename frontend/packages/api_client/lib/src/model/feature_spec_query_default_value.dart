//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'dart:core';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';
import 'package:one_of/any_of.dart';

part 'feature_spec_query_default_value.g.dart';

/// FeatureSpecQueryDefaultValue
@BuiltValue()
abstract class FeatureSpecQueryDefaultValue implements Built<FeatureSpecQueryDefaultValue, FeatureSpecQueryDefaultValueBuilder> {
  /// Any Of [String], [bool], [num]
  AnyOf get anyOf;

  FeatureSpecQueryDefaultValue._();

  factory FeatureSpecQueryDefaultValue([void updates(FeatureSpecQueryDefaultValueBuilder b)]) = _$FeatureSpecQueryDefaultValue;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecQueryDefaultValueBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecQueryDefaultValue> get serializer => _$FeatureSpecQueryDefaultValueSerializer();
}

class _$FeatureSpecQueryDefaultValueSerializer implements PrimitiveSerializer<FeatureSpecQueryDefaultValue> {
  @override
  final Iterable<Type> types = const [FeatureSpecQueryDefaultValue, _$FeatureSpecQueryDefaultValue];

  @override
  final String wireName = r'FeatureSpecQueryDefaultValue';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecQueryDefaultValue object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecQueryDefaultValue object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final anyOf = object.anyOf;
    return serializers.serialize(anyOf, specifiedType: FullType(AnyOf, anyOf.valueTypes.map((type) => FullType(type)).toList()))!;
  }

  @override
  FeatureSpecQueryDefaultValue deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecQueryDefaultValueBuilder();
    Object? anyOfDataSrc;
    final targetType = const FullType(AnyOf, [FullType(bool), FullType(num), FullType(String), ]);
    anyOfDataSrc = serialized;
    result.anyOf = serializers.deserialize(anyOfDataSrc, specifiedType: targetType) as AnyOf;
    return result.build();
  }
}

