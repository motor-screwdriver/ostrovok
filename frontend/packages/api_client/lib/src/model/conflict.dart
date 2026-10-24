//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/conflict_value.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'conflict.g.dart';

/// Conflict
///
/// Properties:
/// * [values] 
/// * [questionId] 
@BuiltValue()
abstract class Conflict implements Built<Conflict, ConflictBuilder> {
  @BuiltValueField(wireName: r'values')
  BuiltList<ConflictValue> get values;

  @BuiltValueField(wireName: r'question_id')
  String? get questionId;

  Conflict._();

  factory Conflict([void updates(ConflictBuilder b)]) = _$Conflict;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ConflictBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Conflict> get serializer => _$ConflictSerializer();
}

class _$ConflictSerializer implements PrimitiveSerializer<Conflict> {
  @override
  final Iterable<Type> types = const [Conflict, _$Conflict];

  @override
  final String wireName = r'Conflict';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Conflict object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'values';
    yield serializers.serialize(
      object.values,
      specifiedType: const FullType(BuiltList, [FullType(ConflictValue)]),
    );
    if (object.questionId != null) {
      yield r'question_id';
      yield serializers.serialize(
        object.questionId,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    Conflict object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ConflictBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'values':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(ConflictValue)]),
          ) as BuiltList<ConflictValue>;
          result.values.replace(valueDes);
          break;
        case r'question_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.questionId = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Conflict deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ConflictBuilder();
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

