//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'explanation_sentence.g.dart';

/// ExplanationSentence
///
/// Properties:
/// * [text] 
/// * [observationIds] 
@BuiltValue()
abstract class ExplanationSentence implements Built<ExplanationSentence, ExplanationSentenceBuilder> {
  @BuiltValueField(wireName: r'text')
  String get text;

  @BuiltValueField(wireName: r'observation_ids')
  BuiltList<String> get observationIds;

  ExplanationSentence._();

  factory ExplanationSentence([void updates(ExplanationSentenceBuilder b)]) = _$ExplanationSentence;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ExplanationSentenceBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ExplanationSentence> get serializer => _$ExplanationSentenceSerializer();
}

class _$ExplanationSentenceSerializer implements PrimitiveSerializer<ExplanationSentence> {
  @override
  final Iterable<Type> types = const [ExplanationSentence, _$ExplanationSentence];

  @override
  final String wireName = r'ExplanationSentence';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ExplanationSentence object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
    yield r'observation_ids';
    yield serializers.serialize(
      object.observationIds,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    ExplanationSentence object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ExplanationSentenceBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.text = valueDes;
          break;
        case r'observation_ids':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.observationIds.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ExplanationSentence deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ExplanationSentenceBuilder();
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

