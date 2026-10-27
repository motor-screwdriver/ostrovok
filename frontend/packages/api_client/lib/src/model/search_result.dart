//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/search_result_rooms.dart';
import 'package:odin_api/src/model/hotel_summary.dart';
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/explanation.dart';
import 'package:odin_api/src/model/attention_warning.dart';
import 'package:odin_api/src/model/feature_match.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'search_result.g.dart';

/// SearchResult
///
/// Properties:
/// * [hotel] 
/// * [score] 
/// * [matchedCount] 
/// * [totalConditions] 
/// * [independentlyVerifiedCount] 
/// * [matches] 
/// * [attention] - Известный дискомфорт (стройка, шум квартала) — честно предупреждаем в карточке
/// * [explanation] 
/// * [rooms] 
@BuiltValue()
abstract class SearchResult implements Built<SearchResult, SearchResultBuilder> {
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

  /// Известный дискомфорт (стройка, шум квартала) — честно предупреждаем в карточке
  @BuiltValueField(wireName: r'attention')
  BuiltList<AttentionWarning>? get attention;

  @BuiltValueField(wireName: r'explanation')
  Explanation get explanation;

  @BuiltValueField(wireName: r'rooms')
  SearchResultRooms? get rooms;

  SearchResult._();

  factory SearchResult([void updates(SearchResultBuilder b)]) = _$SearchResult;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SearchResultBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SearchResult> get serializer => _$SearchResultSerializer();
}

class _$SearchResultSerializer implements PrimitiveSerializer<SearchResult> {
  @override
  final Iterable<Type> types = const [SearchResult, _$SearchResult];

  @override
  final String wireName = r'SearchResult';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SearchResult object, {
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
    if (object.rooms != null) {
      yield r'rooms';
      yield serializers.serialize(
        object.rooms,
        specifiedType: const FullType(SearchResultRooms),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    SearchResult object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SearchResultBuilder result,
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
        case r'rooms':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SearchResultRooms),
          ) as SearchResultRooms;
          result.rooms.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SearchResult deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SearchResultBuilder();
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

