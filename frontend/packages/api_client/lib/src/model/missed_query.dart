//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'missed_query.g.dart';

/// MissedQuery
///
/// Properties:
/// * [featureCode] 
/// * [title] - Русское название признака из каталога
/// * [timesAsked] 
/// * [lastQuery] - Последняя фраза гостя с этим условием
/// * [lastAt] 
@BuiltValue()
abstract class MissedQuery implements Built<MissedQuery, MissedQueryBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  /// Русское название признака из каталога
  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'times_asked')
  int get timesAsked;

  /// Последняя фраза гостя с этим условием
  @BuiltValueField(wireName: r'last_query')
  String get lastQuery;

  @BuiltValueField(wireName: r'last_at')
  DateTime get lastAt;

  MissedQuery._();

  factory MissedQuery([void updates(MissedQueryBuilder b)]) = _$MissedQuery;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MissedQueryBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MissedQuery> get serializer => _$MissedQuerySerializer();
}

class _$MissedQuerySerializer implements PrimitiveSerializer<MissedQuery> {
  @override
  final Iterable<Type> types = const [MissedQuery, _$MissedQuery];

  @override
  final String wireName = r'MissedQuery';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MissedQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'feature_code';
    yield serializers.serialize(
      object.featureCode,
      specifiedType: const FullType(String),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'times_asked';
    yield serializers.serialize(
      object.timesAsked,
      specifiedType: const FullType(int),
    );
    yield r'last_query';
    yield serializers.serialize(
      object.lastQuery,
      specifiedType: const FullType(String),
    );
    yield r'last_at';
    yield serializers.serialize(
      object.lastAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MissedQuery object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MissedQueryBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'feature_code':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.featureCode = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'times_asked':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.timesAsked = valueDes;
          break;
        case r'last_query':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.lastQuery = valueDes;
          break;
        case r'last_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.lastAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MissedQuery deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MissedQueryBuilder();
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

