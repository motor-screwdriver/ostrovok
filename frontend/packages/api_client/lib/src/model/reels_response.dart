//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/parsed_query.dart';
import 'package:odin_api/src/model/search_result.dart';
import 'package:odin_api/src/model/reel.dart';
import 'package:odin_api/src/model/pending_feature.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'reels_response.g.dart';

/// ReelsResponse
///
/// Properties:
/// * [queryId] 
/// * [query] 
/// * [parsed] 
/// * [results] 
/// * [needsVerification] - Нет совпавших условий либо ещё не проверен явный жёсткий фильтр; отдельная группа
/// * [pendingFeatures] 
/// * [degraded] - Что работало в деградации (llm, mcp:noise, ...)
@BuiltValue()
abstract class ReelsResponse implements Built<ReelsResponse, ReelsResponseBuilder> {
  @BuiltValueField(wireName: r'query_id')
  String get queryId;

  @BuiltValueField(wireName: r'query')
  String get query;

  @BuiltValueField(wireName: r'parsed')
  ParsedQuery get parsed;

  @BuiltValueField(wireName: r'results')
  BuiltList<Reel> get results;

  /// Нет совпавших условий либо ещё не проверен явный жёсткий фильтр; отдельная группа
  @BuiltValueField(wireName: r'needs_verification')
  BuiltList<SearchResult>? get needsVerification;

  @BuiltValueField(wireName: r'pending_features')
  BuiltList<PendingFeature> get pendingFeatures;

  /// Что работало в деградации (llm, mcp:noise, ...)
  @BuiltValueField(wireName: r'degraded')
  BuiltList<String> get degraded;

  ReelsResponse._();

  factory ReelsResponse([void updates(ReelsResponseBuilder b)]) = _$ReelsResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ReelsResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ReelsResponse> get serializer => _$ReelsResponseSerializer();
}

class _$ReelsResponseSerializer implements PrimitiveSerializer<ReelsResponse> {
  @override
  final Iterable<Type> types = const [ReelsResponse, _$ReelsResponse];

  @override
  final String wireName = r'ReelsResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ReelsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'query_id';
    yield serializers.serialize(
      object.queryId,
      specifiedType: const FullType(String),
    );
    yield r'query';
    yield serializers.serialize(
      object.query,
      specifiedType: const FullType(String),
    );
    yield r'parsed';
    yield serializers.serialize(
      object.parsed,
      specifiedType: const FullType(ParsedQuery),
    );
    yield r'results';
    yield serializers.serialize(
      object.results,
      specifiedType: const FullType(BuiltList, [FullType(Reel)]),
    );
    if (object.needsVerification != null) {
      yield r'needs_verification';
      yield serializers.serialize(
        object.needsVerification,
        specifiedType: const FullType(BuiltList, [FullType(SearchResult)]),
      );
    }
    yield r'pending_features';
    yield serializers.serialize(
      object.pendingFeatures,
      specifiedType: const FullType(BuiltList, [FullType(PendingFeature)]),
    );
    yield r'degraded';
    yield serializers.serialize(
      object.degraded,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    ReelsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ReelsResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'query_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.queryId = valueDes;
          break;
        case r'query':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.query = valueDes;
          break;
        case r'parsed':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ParsedQuery),
          ) as ParsedQuery;
          result.parsed.replace(valueDes);
          break;
        case r'results':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Reel)]),
          ) as BuiltList<Reel>;
          result.results.replace(valueDes);
          break;
        case r'needs_verification':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(SearchResult)]),
          ) as BuiltList<SearchResult>;
          result.needsVerification.replace(valueDes);
          break;
        case r'pending_features':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(PendingFeature)]),
          ) as BuiltList<PendingFeature>;
          result.pendingFeatures.replace(valueDes);
          break;
        case r'degraded':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.degraded.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ReelsResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ReelsResponseBuilder();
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

