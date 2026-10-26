//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/hotel_summary.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/explanation.dart';
import 'package:odin_api/src/model/attention_warning.dart';
import 'package:odin_api/src/model/feature_match.dart';
import 'package:odin_api/src/model/media.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'reel.g.dart';

/// Reel
///
/// Properties:
/// * [hotel] 
/// * [score] 
/// * [matchedCount] 
/// * [totalConditions] 
/// * [independentlyVerifiedCount] 
/// * [matches] 
/// * [attention] - Известный дискомфорт (стройка, шум квартала) — те же предупреждания, что в выдаче
/// * [explanation] 
/// * [videoUrl] - Короткое видео отеля; null — интерфейс показывает слайдшоу из photos
/// * [photos] - До 10 фотографий для слайдшоу, когда видео нет
@BuiltValue()
abstract class Reel implements Built<Reel, ReelBuilder> {
  @BuiltValueField(wireName: r'hotel')
  HotelSummary get hotel;

  @BuiltValueField(wireName: r'score')
  num get score;

  @BuiltValueField(wireName: r'matched_count')
  int? get matchedCount;

  @BuiltValueField(wireName: r'total_conditions')
  int? get totalConditions;

  @BuiltValueField(wireName: r'independently_verified_count')
  int? get independentlyVerifiedCount;

  @BuiltValueField(wireName: r'matches')
  BuiltList<FeatureMatch> get matches;

  /// Известный дискомфорт (стройка, шум квартала) — те же предупреждания, что в выдаче
  @BuiltValueField(wireName: r'attention')
  BuiltList<AttentionWarning>? get attention;

  @BuiltValueField(wireName: r'explanation')
  Explanation get explanation;

  /// Короткое видео отеля; null — интерфейс показывает слайдшоу из photos
  @BuiltValueField(wireName: r'video_url')
  String? get videoUrl;

  /// До 10 фотографий для слайдшоу, когда видео нет
  @BuiltValueField(wireName: r'photos')
  BuiltList<Media> get photos;

  Reel._();

  factory Reel([void updates(ReelBuilder b)]) = _$Reel;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ReelBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Reel> get serializer => _$ReelSerializer();
}

class _$ReelSerializer implements PrimitiveSerializer<Reel> {
  @override
  final Iterable<Type> types = const [Reel, _$Reel];

  @override
  final String wireName = r'Reel';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Reel object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'hotel';
    yield serializers.serialize(
      object.hotel,
      specifiedType: const FullType(HotelSummary),
    );
    yield r'score';
    yield serializers.serialize(
      object.score,
      specifiedType: const FullType(num),
    );
    if (object.matchedCount != null) {
      yield r'matched_count';
      yield serializers.serialize(
        object.matchedCount,
        specifiedType: const FullType(int),
      );
    }
    if (object.totalConditions != null) {
      yield r'total_conditions';
      yield serializers.serialize(
        object.totalConditions,
        specifiedType: const FullType(int),
      );
    }
    if (object.independentlyVerifiedCount != null) {
      yield r'independently_verified_count';
      yield serializers.serialize(
        object.independentlyVerifiedCount,
        specifiedType: const FullType(int),
      );
    }
    yield r'matches';
    yield serializers.serialize(
      object.matches,
      specifiedType: const FullType(BuiltList, [FullType(FeatureMatch)]),
    );
    if (object.attention != null) {
      yield r'attention';
      yield serializers.serialize(
        object.attention,
        specifiedType: const FullType(BuiltList, [FullType(AttentionWarning)]),
      );
    }
    yield r'explanation';
    yield serializers.serialize(
      object.explanation,
      specifiedType: const FullType(Explanation),
    );
    yield r'video_url';
    yield object.videoUrl == null ? null : serializers.serialize(
      object.videoUrl,
      specifiedType: const FullType.nullable(String),
    );
    yield r'photos';
    yield serializers.serialize(
      object.photos,
      specifiedType: const FullType(BuiltList, [FullType(Media)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    Reel object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ReelBuilder result,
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
        case r'score':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.score = valueDes;
          break;
        case r'matched_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.matchedCount = valueDes;
          break;
        case r'total_conditions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.totalConditions = valueDes;
          break;
        case r'independently_verified_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.independentlyVerifiedCount = valueDes;
          break;
        case r'matches':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(FeatureMatch)]),
          ) as BuiltList<FeatureMatch>;
          result.matches.replace(valueDes);
          break;
        case r'attention':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(AttentionWarning)]),
          ) as BuiltList<AttentionWarning>;
          result.attention.replace(valueDes);
          break;
        case r'explanation':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(Explanation),
          ) as Explanation;
          result.explanation.replace(valueDes);
          break;
        case r'video_url':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.videoUrl = valueDes;
          break;
        case r'photos':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Media)]),
          ) as BuiltList<Media>;
          result.photos.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Reel deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ReelBuilder();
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

