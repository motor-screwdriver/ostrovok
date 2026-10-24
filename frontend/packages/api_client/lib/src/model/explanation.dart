//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/explanation_sentence.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'explanation.g.dart';

/// Explanation
///
/// Properties:
/// * [text] 
/// * [sentences] 
/// * [generatedBy] 
@BuiltValue()
abstract class Explanation implements Built<Explanation, ExplanationBuilder> {
  @BuiltValueField(wireName: r'text')
  String get text;

  @BuiltValueField(wireName: r'sentences')
  BuiltList<ExplanationSentence> get sentences;

  @BuiltValueField(wireName: r'generated_by')
  ExplanationGeneratedByEnum get generatedBy;
  // enum generatedByEnum {  llm,  cassette,  template,  };

  Explanation._();

  factory Explanation([void updates(ExplanationBuilder b)]) = _$Explanation;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ExplanationBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<Explanation> get serializer => _$ExplanationSerializer();
}

class _$ExplanationSerializer implements PrimitiveSerializer<Explanation> {
  @override
  final Iterable<Type> types = const [Explanation, _$Explanation];

  @override
  final String wireName = r'Explanation';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    Explanation object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
    yield r'sentences';
    yield serializers.serialize(
      object.sentences,
      specifiedType: const FullType(BuiltList, [FullType(ExplanationSentence)]),
    );
    yield r'generated_by';
    yield serializers.serialize(
      object.generatedBy,
      specifiedType: const FullType(ExplanationGeneratedByEnum),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    Explanation object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ExplanationBuilder result,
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
        case r'sentences':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(ExplanationSentence)]),
          ) as BuiltList<ExplanationSentence>;
          result.sentences.replace(valueDes);
          break;
        case r'generated_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(ExplanationGeneratedByEnum),
          ) as ExplanationGeneratedByEnum;
          result.generatedBy = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  Explanation deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ExplanationBuilder();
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

class ExplanationGeneratedByEnum extends EnumClass {

  @BuiltValueEnumConst(wireName: r'llm')
  static const ExplanationGeneratedByEnum llm = _$explanationGeneratedByEnum_llm;
  @BuiltValueEnumConst(wireName: r'cassette')
  static const ExplanationGeneratedByEnum cassette = _$explanationGeneratedByEnum_cassette;
  @BuiltValueEnumConst(wireName: r'template')
  static const ExplanationGeneratedByEnum template = _$explanationGeneratedByEnum_template;

  static Serializer<ExplanationGeneratedByEnum> get serializer => _$explanationGeneratedByEnumSerializer;

  const ExplanationGeneratedByEnum._(String name): super(name);

  static BuiltSet<ExplanationGeneratedByEnum> get values => _$explanationGeneratedByEnumValues;
  static ExplanationGeneratedByEnum valueOf(String name) => _$explanationGeneratedByEnumValueOf(name);
}

