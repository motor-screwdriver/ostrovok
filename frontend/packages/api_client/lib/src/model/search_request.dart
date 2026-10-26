//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/date.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'search_request.g.dart';

/// SearchRequest
///
/// Properties:
/// * [query] 
/// * [limit] 
/// * [dateFrom] - Даты поездки. Влияют на «события рядом» (считаются на даты через MCP для лучших кандидатов; при сбое MCP — сохранённое значение и degraded mcp:city) и на сезонные признаки (море, закат, климат по месяцам поездки). Одна дата — поездка на один день.
/// * [dateTo] 
/// * [createMissingFeatures] - false (по умолчанию) — непонятые части запроса возвращаются в pending_features со статусом proposed как предложение создать признак (создание — POST /features/request). true — поиск сам ставит задачи агенту нового признака.
@BuiltValue()
abstract class SearchRequest implements Built<SearchRequest, SearchRequestBuilder> {
  @BuiltValueField(wireName: r'query')
  String get query;

  @BuiltValueField(wireName: r'limit')
  int? get limit;

  /// Даты поездки. Влияют на «события рядом» (считаются на даты через MCP для лучших кандидатов; при сбое MCP — сохранённое значение и degraded mcp:city) и на сезонные признаки (море, закат, климат по месяцам поездки). Одна дата — поездка на один день.
  @BuiltValueField(wireName: r'date_from')
  Date? get dateFrom;

  @BuiltValueField(wireName: r'date_to')
  Date? get dateTo;

  /// false (по умолчанию) — непонятые части запроса возвращаются в pending_features со статусом proposed как предложение создать признак (создание — POST /features/request). true — поиск сам ставит задачи агенту нового признака.
  @BuiltValueField(wireName: r'create_missing_features')
  bool? get createMissingFeatures;

  SearchRequest._();

  factory SearchRequest([void updates(SearchRequestBuilder b)]) = _$SearchRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SearchRequestBuilder b) => b
      ..limit = 15
      ..createMissingFeatures = false;

  @BuiltValueSerializer(custom: true)
  static Serializer<SearchRequest> get serializer => _$SearchRequestSerializer();
}

class _$SearchRequestSerializer implements PrimitiveSerializer<SearchRequest> {
  @override
  final Iterable<Type> types = const [SearchRequest, _$SearchRequest];

  @override
  final String wireName = r'SearchRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SearchRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'query';
    yield serializers.serialize(
      object.query,
      specifiedType: const FullType(String),
    );
    if (object.limit != null) {
      yield r'limit';
      yield serializers.serialize(
        object.limit,
        specifiedType: const FullType(int),
      );
    }
    if (object.dateFrom != null) {
      yield r'date_from';
      yield serializers.serialize(
        object.dateFrom,
        specifiedType: const FullType.nullable(Date),
      );
    }
    if (object.dateTo != null) {
      yield r'date_to';
      yield serializers.serialize(
        object.dateTo,
        specifiedType: const FullType.nullable(Date),
      );
    }
    if (object.createMissingFeatures != null) {
      yield r'create_missing_features';
      yield serializers.serialize(
        object.createMissingFeatures,
        specifiedType: const FullType(bool),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    SearchRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SearchRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'query':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.query = valueDes;
          break;
        case r'limit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.limit = valueDes;
          break;
        case r'date_from':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Date),
          ) as Date?;
          if (valueDes == null) continue;
          result.dateFrom = valueDes;
          break;
        case r'date_to':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Date),
          ) as Date?;
          if (valueDes == null) continue;
          result.dateTo = valueDes;
          break;
        case r'create_missing_features':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.createMissingFeatures = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SearchRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SearchRequestBuilder();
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

