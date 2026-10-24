//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_info_coverage.g.dart';

/// FeatureInfoCoverage
///
/// Properties:
/// * [unitsTotal] 
/// * [known] 
/// * [unknown] 
/// * [conflict] 
/// * [stale] 
@BuiltValue()
abstract class FeatureInfoCoverage implements Built<FeatureInfoCoverage, FeatureInfoCoverageBuilder> {
  @BuiltValueField(wireName: r'units_total')
  int get unitsTotal;

  @BuiltValueField(wireName: r'known')
  int get known;

  @BuiltValueField(wireName: r'unknown')
  int get unknown;

  @BuiltValueField(wireName: r'conflict')
  int get conflict;

  @BuiltValueField(wireName: r'stale')
  int get stale;

  FeatureInfoCoverage._();

  factory FeatureInfoCoverage([void updates(FeatureInfoCoverageBuilder b)]) = _$FeatureInfoCoverage;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureInfoCoverageBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureInfoCoverage> get serializer => _$FeatureInfoCoverageSerializer();
}

class _$FeatureInfoCoverageSerializer implements PrimitiveSerializer<FeatureInfoCoverage> {
  @override
  final Iterable<Type> types = const [FeatureInfoCoverage, _$FeatureInfoCoverage];

  @override
  final String wireName = r'FeatureInfoCoverage';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureInfoCoverage object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'units_total';
    yield serializers.serialize(
      object.unitsTotal,
      specifiedType: const FullType(int),
    );
    yield r'known';
    yield serializers.serialize(
      object.known,
      specifiedType: const FullType(int),
    );
    yield r'unknown';
    yield serializers.serialize(
      object.unknown,
      specifiedType: const FullType(int),
    );
    yield r'conflict';
    yield serializers.serialize(
      object.conflict,
      specifiedType: const FullType(int),
    );
    yield r'stale';
    yield serializers.serialize(
      object.stale,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureInfoCoverage object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureInfoCoverageBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'units_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.unitsTotal = valueDes;
          break;
        case r'known':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.known = valueDes;
          break;
        case r'unknown':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.unknown = valueDes;
          break;
        case r'conflict':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.conflict = valueDes;
          break;
        case r'stale':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.stale = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureInfoCoverage deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureInfoCoverageBuilder();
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

