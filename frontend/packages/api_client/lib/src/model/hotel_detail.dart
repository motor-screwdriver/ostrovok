//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/feature_value_view.dart';
import 'package:odin_api/src/model/hotel_summary.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/unit.dart';
import 'package:odin_api/src/model/media.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'hotel_detail.g.dart';

/// HotelDetail
///
/// Properties:
/// * [hotel] 
/// * [website] 
/// * [units] 
/// * [features] 
/// * [media] 
/// * [sources] - Записи сведения отеля из источников (osm, overture, tourism_registry)
@BuiltValue()
abstract class HotelDetail implements Built<HotelDetail, HotelDetailBuilder> {
  @BuiltValueField(wireName: r'hotel')
  HotelSummary get hotel;

  @BuiltValueField(wireName: r'website')
  String? get website;

  @BuiltValueField(wireName: r'units')
  BuiltList<Unit> get units;

  @BuiltValueField(wireName: r'features')
  BuiltList<FeatureValueView> get features;

  @BuiltValueField(wireName: r'media')
  BuiltList<Media> get media;

  /// Записи сведения отеля из источников (osm, overture, tourism_registry)
  @BuiltValueField(wireName: r'sources')
  BuiltList<BuiltMap<String, JsonObject?>> get sources;

  HotelDetail._();

  factory HotelDetail([void updates(HotelDetailBuilder b)]) = _$HotelDetail;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(HotelDetailBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<HotelDetail> get serializer => _$HotelDetailSerializer();
}

class _$HotelDetailSerializer implements PrimitiveSerializer<HotelDetail> {
  @override
  final Iterable<Type> types = const [HotelDetail, _$HotelDetail];

  @override
  final String wireName = r'HotelDetail';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    HotelDetail object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel';
    yield serializers.serialize(
      object.hotel,
      specifiedType: const FullType(HotelSummary),
    );
    if (object.website != null) {
      yield r'website';
      yield serializers.serialize(
        object.website,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'units';
    yield serializers.serialize(
      object.units,
      specifiedType: const FullType(BuiltList, [FullType(Unit)]),
    );
    yield r'features';
    yield serializers.serialize(
      object.features,
      specifiedType: const FullType(BuiltList, [FullType(FeatureValueView)]),
    );
    yield r'media';
    yield serializers.serialize(
      object.media,
      specifiedType: const FullType(BuiltList, [FullType(Media)]),
    );
    yield r'sources';
    yield serializers.serialize(
      object.sources,
      specifiedType: const FullType(BuiltList, [FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)])]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    HotelDetail object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required HotelDetailBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'hotel':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(HotelSummary),
          ) as HotelSummary;
          result.hotel.replace(valueDes);
          break;
        case r'website':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.website = valueDes;
          break;
        case r'units':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Unit)]),
          ) as BuiltList<Unit>;
          result.units.replace(valueDes);
          break;
        case r'features':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(FeatureValueView)]),
          ) as BuiltList<FeatureValueView>;
          result.features.replace(valueDes);
          break;
        case r'media':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Media)]),
          ) as BuiltList<Media>;
          result.media.replace(valueDes);
          break;
        case r'sources':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(BuiltMap, [FullType(String), FullType.nullable(JsonObject)])]),
          ) as BuiltList<BuiltMap<String, JsonObject?>>;
          result.sources.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  HotelDetail deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = HotelDetailBuilder();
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

