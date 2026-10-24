//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'observation.g.dart';

/// Observation
///
/// Properties:
/// * [id] 
/// * [unitId] 
/// * [featureCode] 
/// * [value] - Скаляр значения признака (bool | number | string) или null
/// * [details] 
/// * [source_] 
/// * [sourceVersion] 
/// * [method] 
/// * [confidence] 
/// * [evidence] 
/// * [observedAt] 
@BuiltValue()
abstract class Observation implements Built<Observation, ObservationBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'unit_id')
  String get unitId;

  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  /// Скаляр значения признака (bool | number | string) или null
  @BuiltValueField(wireName: r'value')
  JsonObject? get value;

  @BuiltValueField(wireName: r'details')
  BuiltMap<String, JsonObject?>? get details;

  @BuiltValueField(wireName: r'source')
  String get source_;

  @BuiltValueField(wireName: r'source_version')
  String get sourceVersion;

  @BuiltValueField(wireName: r'method')
  ObservationMethodEnum get method;
  // enum methodEnum {  geo_compute,  official_dataset,  osm_tag,  text_extract,  hotelier,  composite,  };

  @BuiltValueField(wireName: r'confidence')
  num get confidence;

  @BuiltValueField(wireName: r'evidence')
  JsonObject get evidence;

  @BuiltValueField(wireName: r'observed_at')
  DateTime get observedAt;

  Observation._();

  factory Observation([void updates(ObservationBuilder b)]) = _$Observation;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ObservationBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Observation> get serializer => _$ObservationSerializer();
}

class _$ObservationSerializer implements PrimitiveSerializer<Observation> {
  @override
  final Iterable<Type> types = const [Observation, _$Observation];

  @override
  final String wireName = r'Observation';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Observation object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'unit_id';
    yield serializers.serialize(
      object.unitId,
      specifiedType: const FullType(String),
    );
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    if (object.value != null) {
      yield r'value';
      yield serializers.serialize(
        object.value,
        specifiedType: const FullType.nullable(JsonObject),
      );
    }
    if (object.details != null) {
      yield r'details';
      yield serializers.serialize(
        object.details,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
      );
    }
    yield r'source';
    yield serializers.serialize(
      object.source_,
      specifiedType: const FullType(String),
    );
    yield r'source_version';
    yield serializers.serialize(
      object.sourceVersion,
      specifiedType: const FullType(String),
    );
    yield r'method';
    yield serializers.serialize(
      object.method,
      specifiedType: const FullType(ObservationMethodEnum),
    );
    yield r'confidence';
    yield serializers.serialize(
      object.confidence,
      specifiedType: const FullType(num),
    );
    yield r'evidence';
    yield serializers.serialize(
      object.evidence,
      specifiedType: const FullType(JsonObject),
    );
    yield r'observed_at';
    yield serializers.serialize(
      object.observedAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    Observation object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ObservationBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.id = valueDes;
          break;
        case r'unit_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.unitId = valueDes;
          break;
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'value':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.value = valueDes;
          break;
        case r'details':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)]),
          ) as BuiltMap<String, JsonObject?>;
          result.details.replace(valueDes);
          break;
        case r'source':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.source_ = valueDes;
          break;
        case r'source_version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.sourceVersion = valueDes;
          break;
        case r'method':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ObservationMethodEnum),
          ) as ObservationMethodEnum;
          result.method = valueDes;
          break;
        case r'confidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.confidence = valueDes;
          break;
        case r'evidence':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(JsonObject),
          ) as JsonObject;
          result.evidence = valueDes;
          break;
        case r'observed_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.observedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Observation deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ObservationBuilder();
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

class ObservationMethodEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'geo_compute')
  static const ObservationMethodEnum geoCompute = _$observationMethodEnum_geoCompute;
  @BuiltValueEnumConst(wireName: r'official_dataset')
  static const ObservationMethodEnum officialDataset = _$observationMethodEnum_officialDataset;
  @BuiltValueEnumConst(wireName: r'osm_tag')
  static const ObservationMethodEnum osmTag = _$observationMethodEnum_osmTag;
  @BuiltValueEnumConst(wireName: r'text_extract')
  static const ObservationMethodEnum textExtract = _$observationMethodEnum_textExtract;
  @BuiltValueEnumConst(wireName: r'hotelier')
  static const ObservationMethodEnum hotelier = _$observationMethodEnum_hotelier;
  @BuiltValueEnumConst(wireName: r'composite')
  static const ObservationMethodEnum composite = _$observationMethodEnum_composite;

  static Serializer<ObservationMethodEnum> get serializer => _$observationMethodEnumSerializer;

  const ObservationMethodEnum._(String name): super(name);

  static BuiltSet<ObservationMethodEnum> get values => _$observationMethodEnumValues;
  static ObservationMethodEnum valueOf(String name) => _$observationMethodEnumValueOf(name);
}

