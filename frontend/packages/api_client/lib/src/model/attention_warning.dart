//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attention_warning.g.dart';

/// AttentionWarning
///
/// Properties:
/// * [featureCode] 
/// * [title] 
@BuiltValue()
abstract class AttentionWarning implements Built<AttentionWarning, AttentionWarningBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  AttentionWarning._();

  factory AttentionWarning([void updates(AttentionWarningBuilder b)]) = _$AttentionWarning;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AttentionWarningBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AttentionWarning> get serializer => _$AttentionWarningSerializer();
}

class _$AttentionWarningSerializer implements PrimitiveSerializer<AttentionWarning> {
  @override
  final Iterable<Type> types = const [AttentionWarning, _$AttentionWarning];

  @override
  final String wireName = r'AttentionWarning';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AttentionWarning object, {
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
  }

  @override
  Object serialize(
    Serializers serializers,
    AttentionWarning object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AttentionWarningBuilder result,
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
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AttentionWarning deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AttentionWarningBuilder();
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

