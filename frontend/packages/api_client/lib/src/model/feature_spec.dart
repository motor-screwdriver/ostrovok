//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/feature_spec_tool_hints_inner.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/feature_spec_query.dart';
import 'package:odin_api/src/model/feature_spec_value_schema.dart';
import 'package:odin_api/src/model/feature_spec_ask_hotelier.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec.g.dart';

/// FeatureSpec
///
/// Properties:
/// * [code] 
/// * [titleRu] 
/// * [descriptionRu] - Естественный язык — его читает агент сбора
/// * [group] 
/// * [valueSchema] 
/// * [level] 
/// * [ttlDays] 
/// * [toolHints] 
/// * [askHotelier] 
/// * [compositeOf] 
/// * [query] 
/// * [attention] - Дискомфорт: показываем в «Что стоит знать», даже если не спрашивали
/// * [status] 
/// * [createdBy] 
/// * [version] 
@BuiltValue()
abstract class FeatureSpec implements Built<FeatureSpec, FeatureSpecBuilder> {
  @BuiltValueField(wireName: r'code')
  String get code;

  @BuiltValueField(wireName: r'title_ru')
  String get titleRu;

  /// Естественный язык — его читает агент сбора
  @BuiltValueField(wireName: r'description_ru')
  String get descriptionRu;

  @BuiltValueField(wireName: r'group')
  FeatureSpecGroupEnum get group;
  // enum groupEnum {  view_light,  noise,  access,  night_family,  environment,  connectivity,  building,  hotelier,  composite,  };

  @BuiltValueField(wireName: r'value_schema')
  FeatureSpecValueSchema get valueSchema;

  @BuiltValueField(wireName: r'level')
  FeatureSpecLevelEnum get level;
  // enum levelEnum {  region,  area,  hotel,  facade,  floor_band,  room,  };

  @BuiltValueField(wireName: r'ttl_days')
  int get ttlDays;

  @BuiltValueField(wireName: r'tool_hints')
  BuiltList<FeatureSpecToolHintsInner>? get toolHints;

  @BuiltValueField(wireName: r'ask_hotelier')
  FeatureSpecAskHotelier? get askHotelier;

  @BuiltValueField(wireName: r'composite_of')
  BuiltList<String>? get compositeOf;

  @BuiltValueField(wireName: r'query')
  FeatureSpecQuery? get query;

  /// Дискомфорт: показываем в «Что стоит знать», даже если не спрашивали
  @BuiltValueField(wireName: r'attention')
  bool? get attention;

  @BuiltValueField(wireName: r'status')
  FeatureSpecStatusEnum? get status;
  // enum statusEnum {  stable,  experimental,  };

  @BuiltValueField(wireName: r'created_by')
  FeatureSpecCreatedByEnum? get createdBy;
  // enum createdByEnum {  seed,  agent,  human,  };

  @BuiltValueField(wireName: r'version')
  int? get version;

  FeatureSpec._();

  factory FeatureSpec([void updates(FeatureSpecBuilder b)]) = _$FeatureSpec;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecBuilder b) => b
      ..attention = false
      ..status = FeatureSpecStatusEnum.valueOf('stable')
      ..createdBy = FeatureSpecCreatedByEnum.valueOf('seed')
      ..version = 1;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpec> get serializer => _$FeatureSpecSerializer();
}

class _$FeatureSpecSerializer implements PrimitiveSerializer<FeatureSpec> {
  @override
  final Iterable<Type> types = const [FeatureSpec, _$FeatureSpec];

  @override
  final String wireName = r'FeatureSpec';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpec object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'code';
    yield serializers.serialize(
      object.code,
      specifiedType: const FullType(String),
    );
    yield r'title_ru';
    yield serializers.serialize(
      object.titleRu,
      specifiedType: const FullType(String),
    );
    yield r'description_ru';
    yield serializers.serialize(
      object.descriptionRu,
      specifiedType: const FullType(String),
    );
    yield r'group';
    yield serializers.serialize(
      object.group,
      specifiedType: const FullType(FeatureSpecGroupEnum),
    );
    yield r'value_schema';
    yield serializers.serialize(
      object.valueSchema,
      specifiedType: const FullType(FeatureSpecValueSchema),
    );
    yield r'level';
    yield serializers.serialize(
      object.level,
      specifiedType: const FullType(FeatureSpecLevelEnum),
    );
    yield r'ttl_days';
    yield serializers.serialize(
      object.ttlDays,
      specifiedType: const FullType(int),
    );
    if (object.toolHints != null) {
      yield r'tool_hints';
      yield serializers.serialize(
        object.toolHints,
        specifiedType: const FullType(BuiltList, [FullType(FeatureSpecToolHintsInner)]),
      );
    }
    if (object.askHotelier != null) {
      yield r'ask_hotelier';
      yield serializers.serialize(
        object.askHotelier,
        specifiedType: const FullType.nullable(FeatureSpecAskHotelier),
      );
    }
    if (object.compositeOf != null) {
      yield r'composite_of';
      yield serializers.serialize(
        object.compositeOf,
        specifiedType: const FullType(BuiltList, [FullType(String)]),
      );
    }
    if (object.query != null) {
      yield r'query';
      yield serializers.serialize(
        object.query,
        specifiedType: const FullType(FeatureSpecQuery),
      );
    }
    if (object.attention != null) {
      yield r'attention';
      yield serializers.serialize(
        object.attention,
        specifiedType: const FullType(bool),
      );
    }
    if (object.status != null) {
      yield r'status';
      yield serializers.serialize(
        object.status,
        specifiedType: const FullType(FeatureSpecStatusEnum),
      );
    }
    if (object.createdBy != null) {
      yield r'created_by';
      yield serializers.serialize(
        object.createdBy,
        specifiedType: const FullType(FeatureSpecCreatedByEnum),
      );
    }
    if (object.version != null) {
      yield r'version';
      yield serializers.serialize(
        object.version,
        specifiedType: const FullType(int),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpec object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.code = valueDes;
          break;
        case r'title_ru':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.titleRu = valueDes;
          break;
        case r'description_ru':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.descriptionRu = valueDes;
          break;
        case r'group':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecGroupEnum),
          ) as FeatureSpecGroupEnum;
          result.group = valueDes;
          break;
        case r'value_schema':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecValueSchema),
          ) as FeatureSpecValueSchema;
          result.valueSchema.replace(valueDes);
          break;
        case r'level':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecLevelEnum),
          ) as FeatureSpecLevelEnum;
          result.level = valueDes;
          break;
        case r'ttl_days':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.ttlDays = valueDes;
          break;
        case r'tool_hints':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(FeatureSpecToolHintsInner)]),
          ) as BuiltList<FeatureSpecToolHintsInner>;
          result.toolHints.replace(valueDes);
          break;
        case r'ask_hotelier':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(FeatureSpecAskHotelier),
          ) as FeatureSpecAskHotelier?;
          if (valueDes == null) continue;
          result.askHotelier.replace(valueDes);
          break;
        case r'composite_of':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.compositeOf.replace(valueDes);
          break;
        case r'query':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecQuery),
          ) as FeatureSpecQuery;
          result.query.replace(valueDes);
          break;
        case r'attention':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.attention = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecStatusEnum),
          ) as FeatureSpecStatusEnum;
          result.status = valueDes;
          break;
        case r'created_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(FeatureSpecCreatedByEnum),
          ) as FeatureSpecCreatedByEnum;
          result.createdBy = valueDes;
          break;
        case r'version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.version = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpec deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecBuilder();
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

class FeatureSpecGroupEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'view_light')
  static const FeatureSpecGroupEnum viewLight = _$featureSpecGroupEnum_viewLight;
  @BuiltValueEnumConst(wireName: r'noise')
  static const FeatureSpecGroupEnum noise = _$featureSpecGroupEnum_noise;
  @BuiltValueEnumConst(wireName: r'access')
  static const FeatureSpecGroupEnum access = _$featureSpecGroupEnum_access;
  @BuiltValueEnumConst(wireName: r'night_family')
  static const FeatureSpecGroupEnum nightFamily = _$featureSpecGroupEnum_nightFamily;
  @BuiltValueEnumConst(wireName: r'environment')
  static const FeatureSpecGroupEnum environment = _$featureSpecGroupEnum_environment;
  @BuiltValueEnumConst(wireName: r'connectivity')
  static const FeatureSpecGroupEnum connectivity = _$featureSpecGroupEnum_connectivity;
  @BuiltValueEnumConst(wireName: r'building')
  static const FeatureSpecGroupEnum building = _$featureSpecGroupEnum_building;
  @BuiltValueEnumConst(wireName: r'hotelier')
  static const FeatureSpecGroupEnum hotelier = _$featureSpecGroupEnum_hotelier;
  @BuiltValueEnumConst(wireName: r'composite')
  static const FeatureSpecGroupEnum composite = _$featureSpecGroupEnum_composite;

  static Serializer<FeatureSpecGroupEnum> get serializer => _$featureSpecGroupEnumSerializer;

  const FeatureSpecGroupEnum._(String name): super(name);

  static BuiltSet<FeatureSpecGroupEnum> get values => _$featureSpecGroupEnumValues;
  static FeatureSpecGroupEnum valueOf(String name) => _$featureSpecGroupEnumValueOf(name);
}

class FeatureSpecLevelEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'region')
  static const FeatureSpecLevelEnum region = _$featureSpecLevelEnum_region;
  @BuiltValueEnumConst(wireName: r'area')
  static const FeatureSpecLevelEnum area = _$featureSpecLevelEnum_area;
  @BuiltValueEnumConst(wireName: r'hotel')
  static const FeatureSpecLevelEnum hotel = _$featureSpecLevelEnum_hotel;
  @BuiltValueEnumConst(wireName: r'facade')
  static const FeatureSpecLevelEnum facade = _$featureSpecLevelEnum_facade;
  @BuiltValueEnumConst(wireName: r'floor_band')
  static const FeatureSpecLevelEnum floorBand = _$featureSpecLevelEnum_floorBand;
  @BuiltValueEnumConst(wireName: r'room')
  static const FeatureSpecLevelEnum room = _$featureSpecLevelEnum_room;

  static Serializer<FeatureSpecLevelEnum> get serializer => _$featureSpecLevelEnumSerializer;

  const FeatureSpecLevelEnum._(String name): super(name);

  static BuiltSet<FeatureSpecLevelEnum> get values => _$featureSpecLevelEnumValues;
  static FeatureSpecLevelEnum valueOf(String name) => _$featureSpecLevelEnumValueOf(name);
}

class FeatureSpecStatusEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'stable')
  static const FeatureSpecStatusEnum stable = _$featureSpecStatusEnum_stable;
  @BuiltValueEnumConst(wireName: r'experimental')
  static const FeatureSpecStatusEnum experimental = _$featureSpecStatusEnum_experimental;

  static Serializer<FeatureSpecStatusEnum> get serializer => _$featureSpecStatusEnumSerializer;

  const FeatureSpecStatusEnum._(String name): super(name);

  static BuiltSet<FeatureSpecStatusEnum> get values => _$featureSpecStatusEnumValues;
  static FeatureSpecStatusEnum valueOf(String name) => _$featureSpecStatusEnumValueOf(name);
}

class FeatureSpecCreatedByEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'seed')
  static const FeatureSpecCreatedByEnum seed = _$featureSpecCreatedByEnum_seed;
  @BuiltValueEnumConst(wireName: r'agent')
  static const FeatureSpecCreatedByEnum agent = _$featureSpecCreatedByEnum_agent;
  @BuiltValueEnumConst(wireName: r'human')
  static const FeatureSpecCreatedByEnum human = _$featureSpecCreatedByEnum_human;

  static Serializer<FeatureSpecCreatedByEnum> get serializer => _$featureSpecCreatedByEnumSerializer;

  const FeatureSpecCreatedByEnum._(String name): super(name);

  static BuiltSet<FeatureSpecCreatedByEnum> get values => _$featureSpecCreatedByEnumValues;
  static FeatureSpecCreatedByEnum valueOf(String name) => _$featureSpecCreatedByEnumValueOf(name);
}

