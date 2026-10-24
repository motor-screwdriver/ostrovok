//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/unit_filter.dart';
import 'package:odin_api/src/model/condition.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'parsed_query.g.dart';

/// ParsedQuery
///
/// Properties:
/// * [must] 
/// * [nice] 
/// * [location] - Код района/квартала из /locations
/// * [unmapped] - Части запроса, которые не легли в каталог
/// * [unitFilter] - Ограничение на юниты для признаков уровня фасада: «с 5 этажа, западная сторона». Нумерация этажей — как в Unit.floor_from/floor_to (0 — первый уровень над улицей)
/// * [parsedBy] 
@BuiltValue()
abstract class ParsedQuery implements Built<ParsedQuery, ParsedQueryBuilder> {
  @BuiltValueField(wireName: r'must')
  BuiltList<Condition> get must;

  @BuiltValueField(wireName: r'nice')
  BuiltList<Condition> get nice;

  /// Код района/квартала из /locations
  @BuiltValueField(wireName: r'location')
  String? get location;

  /// Части запроса, которые не легли в каталог
  @BuiltValueField(wireName: r'unmapped')
  BuiltList<String> get unmapped;

  /// Ограничение на юниты для признаков уровня фасада: «с 5 этажа, западная сторона». Нумерация этажей — как в Unit.floor_from/floor_to (0 — первый уровень над улицей)
  @BuiltValueField(wireName: r'unit_filter')
  UnitFilter? get unitFilter;

  @BuiltValueField(wireName: r'parsed_by')
  ParsedQueryParsedByEnum? get parsedBy;
  // enum parsedByEnum {  llm,  cassette,  rules,  };

  ParsedQuery._();

  factory ParsedQuery([void updates(ParsedQueryBuilder b)]) = _$ParsedQuery;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ParsedQueryBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ParsedQuery> get serializer => _$ParsedQuerySerializer();
}

class _$ParsedQuerySerializer implements PrimitiveSerializer<ParsedQuery> {
  @override
  final Iterable<Type> types = const [ParsedQuery, _$ParsedQuery];

  @override
  final String wireName = r'ParsedQuery';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ParsedQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'must';
    yield serializers.serialize(
      object.must,
      specifiedType: const FullType(BuiltList, [FullType(Condition)]),
    );
    yield r'nice';
    yield serializers.serialize(
      object.nice,
      specifiedType: const FullType(BuiltList, [FullType(Condition)]),
    );
    if (object.location != null) {
      yield r'location';
      yield serializers.serialize(
        object.location,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'unmapped';
    yield serializers.serialize(
      object.unmapped,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    if (object.unitFilter != null) {
      yield r'unit_filter';
      yield serializers.serialize(
        object.unitFilter,
        specifiedType: const FullType.nullable(UnitFilter),
      );
    }
    if (object.parsedBy != null) {
      yield r'parsed_by';
      yield serializers.serialize(
        object.parsedBy,
        specifiedType: const FullType(ParsedQueryParsedByEnum),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    ParsedQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ParsedQueryBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'must':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Condition)]),
          ) as BuiltList<Condition>;
          result.must.replace(valueDes);
          break;
        case r'nice':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(Condition)]),
          ) as BuiltList<Condition>;
          result.nice.replace(valueDes);
          break;
        case r'location':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.location = valueDes;
          break;
        case r'unmapped':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.unmapped.replace(valueDes);
          break;
        case r'unit_filter':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(UnitFilter),
          ) as UnitFilter?;
          if (valueDes == null) continue;
          result.unitFilter.replace(valueDes);
          break;
        case r'parsed_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ParsedQueryParsedByEnum),
          ) as ParsedQueryParsedByEnum;
          result.parsedBy = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ParsedQuery deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ParsedQueryBuilder();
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

class ParsedQueryParsedByEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'llm')
  static const ParsedQueryParsedByEnum llm = _$parsedQueryParsedByEnum_llm;
  @BuiltValueEnumConst(wireName: r'cassette')
  static const ParsedQueryParsedByEnum cassette = _$parsedQueryParsedByEnum_cassette;
  @BuiltValueEnumConst(wireName: r'rules')
  static const ParsedQueryParsedByEnum rules = _$parsedQueryParsedByEnum_rules;

  static Serializer<ParsedQueryParsedByEnum> get serializer => _$parsedQueryParsedByEnumSerializer;

  const ParsedQueryParsedByEnum._(String name): super(name);

  static BuiltSet<ParsedQueryParsedByEnum> get values => _$parsedQueryParsedByEnumValues;
  static ParsedQueryParsedByEnum valueOf(String name) => _$parsedQueryParsedByEnumValueOf(name);
}

