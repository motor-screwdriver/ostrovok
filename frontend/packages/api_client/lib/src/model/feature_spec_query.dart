//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/feature_spec_query_default_value.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec_query.g.dart';

/// FeatureSpecQuery
///
/// Properties:
/// * [synonymsRu] 
/// * [defaultOp] 
/// * [defaultValue] 
/// * [negationOp] 
@BuiltValue()
abstract class FeatureSpecQuery implements Built<FeatureSpecQuery, FeatureSpecQueryBuilder> {
  @BuiltValueField(wireName: r'synonyms_ru')
  BuiltList<String>? get synonymsRu;

  @BuiltValueField(wireName: r'default_op')
  FeatureSpecQueryDefaultOpEnum? get defaultOp;
  // enum defaultOpEnum {  eq,  neq,  lte,  gte,  in,  };

  @BuiltValueField(wireName: r'default_value')
  FeatureSpecQueryDefaultValue? get defaultValue;

  @BuiltValueField(wireName: r'negation_op')
  FeatureSpecQueryNegationOpEnum? get negationOp;
  // enum negationOpEnum {  eq,  neq,  lte,  gte,  in,  };

  FeatureSpecQuery._();

  factory FeatureSpecQuery([void updates(FeatureSpecQueryBuilder b)]) = _$FeatureSpecQuery;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecQueryBuilder b) => b
      ..defaultOp = FeatureSpecQueryDefaultOpEnum.valueOf('eq');

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecQuery> get serializer => _$FeatureSpecQuerySerializer();
}

class _$FeatureSpecQuerySerializer implements PrimitiveSerializer<FeatureSpecQuery> {
  @override
  final Iterable<Type> types = const [FeatureSpecQuery, _$FeatureSpecQuery];

  @override
  final String wireName = r'FeatureSpecQuery';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    if (object.synonymsRu != null) {
      yield r'synonyms_ru';
      yield serializers.serialize(
        object.synonymsRu,
        specifiedType: const FullType(BuiltList, [FullType(String)]),
      );
    }
    if (object.defaultOp != null) {
      yield r'default_op';
      yield serializers.serialize(
        object.defaultOp,
        specifiedType: const FullType(FeatureSpecQueryDefaultOpEnum),
      );
    }
    if (object.defaultValue != null) {
      yield r'default_value';
      yield serializers.serialize(
        object.defaultValue,
        specifiedType: const FullType.nullable(FeatureSpecQueryDefaultValue),
      );
    }
    if (object.negationOp != null) {
      yield r'negation_op';
      yield serializers.serialize(
        object.negationOp,
        specifiedType: const FullType.nullable(FeatureSpecQueryNegationOpEnum),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecQueryBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'synonyms_ru':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.synonymsRu.replace(valueDes);
          break;
        case r'default_op':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecQueryDefaultOpEnum),
          ) as FeatureSpecQueryDefaultOpEnum;
          result.defaultOp = valueDes;
          break;
        case r'default_value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(FeatureSpecQueryDefaultValue),
          ) as FeatureSpecQueryDefaultValue?;
          if (valueDes == null) continue;
          result.defaultValue.replace(valueDes);
          break;
        case r'negation_op':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(FeatureSpecQueryNegationOpEnum),
          ) as FeatureSpecQueryNegationOpEnum?;
          if (valueDes == null) continue;
          result.negationOp = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpecQuery deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecQueryBuilder();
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

class FeatureSpecQueryDefaultOpEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'eq')
  static const FeatureSpecQueryDefaultOpEnum eq = _$featureSpecQueryDefaultOpEnum_eq;
  @BuiltValueEnumConst(wireName: r'neq')
  static const FeatureSpecQueryDefaultOpEnum neq = _$featureSpecQueryDefaultOpEnum_neq;
  @BuiltValueEnumConst(wireName: r'lte')
  static const FeatureSpecQueryDefaultOpEnum lte = _$featureSpecQueryDefaultOpEnum_lte;
  @BuiltValueEnumConst(wireName: r'gte')
  static const FeatureSpecQueryDefaultOpEnum gte = _$featureSpecQueryDefaultOpEnum_gte;
  @BuiltValueEnumConst(wireName: r'in')
  static const FeatureSpecQueryDefaultOpEnum in_ = _$featureSpecQueryDefaultOpEnum_in_;

  static Serializer<FeatureSpecQueryDefaultOpEnum> get serializer => _$featureSpecQueryDefaultOpEnumSerializer;

  const FeatureSpecQueryDefaultOpEnum._(String name): super(name);

  static BuiltSet<FeatureSpecQueryDefaultOpEnum> get values => _$featureSpecQueryDefaultOpEnumValues;
  static FeatureSpecQueryDefaultOpEnum valueOf(String name) => _$featureSpecQueryDefaultOpEnumValueOf(name);
}

class FeatureSpecQueryNegationOpEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'eq')
  static const FeatureSpecQueryNegationOpEnum eq = _$featureSpecQueryNegationOpEnum_eq;
  @BuiltValueEnumConst(wireName: r'neq')
  static const FeatureSpecQueryNegationOpEnum neq = _$featureSpecQueryNegationOpEnum_neq;
  @BuiltValueEnumConst(wireName: r'lte')
  static const FeatureSpecQueryNegationOpEnum lte = _$featureSpecQueryNegationOpEnum_lte;
  @BuiltValueEnumConst(wireName: r'gte')
  static const FeatureSpecQueryNegationOpEnum gte = _$featureSpecQueryNegationOpEnum_gte;
  @BuiltValueEnumConst(wireName: r'in')
  static const FeatureSpecQueryNegationOpEnum in_ = _$featureSpecQueryNegationOpEnum_in_;

  static Serializer<FeatureSpecQueryNegationOpEnum> get serializer => _$featureSpecQueryNegationOpEnumSerializer;

  const FeatureSpecQueryNegationOpEnum._(String name): super(name);

  static BuiltSet<FeatureSpecQueryNegationOpEnum> get values => _$featureSpecQueryNegationOpEnumValues;
  static FeatureSpecQueryNegationOpEnum valueOf(String name) => _$featureSpecQueryNegationOpEnumValueOf(name);
}

