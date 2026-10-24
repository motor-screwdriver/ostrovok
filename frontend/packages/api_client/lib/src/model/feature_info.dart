//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/feature_info_coverage.dart';
import 'package:odin_api/src/model/feature_spec.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_info.g.dart';

/// FeatureInfo
///
/// Properties:
/// * [spec] 
/// * [coverage] 
@BuiltValue()
abstract class FeatureInfo implements Built<FeatureInfo, FeatureInfoBuilder> {
  @BuiltValueField(wireName: r'spec')
  FeatureSpec get spec;

  @BuiltValueField(wireName: r'coverage')
  FeatureInfoCoverage get coverage;

  FeatureInfo._();

  factory FeatureInfo([void updates(FeatureInfoBuilder b)]) = _$FeatureInfo;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureInfoBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureInfo> get serializer => _$FeatureInfoSerializer();
}

class _$FeatureInfoSerializer implements PrimitiveSerializer<FeatureInfo> {
  @override
  final Iterable<Type> types = const [FeatureInfo, _$FeatureInfo];

  @override
  final String wireName = r'FeatureInfo';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'spec';
    yield serializers.serialize(
      object.spec,
      specifiedType: const FullType(FeatureSpec),
    );
    yield r'coverage';
    yield serializers.serialize(
      object.coverage,
      specifiedType: const FullType(FeatureInfoCoverage),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureInfoBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'spec':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpec),
          ) as FeatureSpec;
          result.spec.replace(valueDes);
          break;
        case r'coverage':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureInfoCoverage),
          ) as FeatureInfoCoverage;
          result.coverage.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureInfo deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureInfoBuilder();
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

