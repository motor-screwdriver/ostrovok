//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'feature_spec_ask_hotelier.g.dart';

/// FeatureSpecAskHotelier
///
/// Properties:
/// * [templateRu] 
/// * [fields] - Поле -> тип/описание для разбора ответа
/// * [valueField] - Поле разбора, которое становится значением признака
@BuiltValue()
abstract class FeatureSpecAskHotelier implements Built<FeatureSpecAskHotelier, FeatureSpecAskHotelierBuilder> {
  @BuiltValueField(wireName: r'template_ru')
  String get templateRu;

  /// Поле -> тип/описание для разбора ответа
  @BuiltValueField(wireName: r'fields')
  BuiltMap<String, String>? get fields;

  /// Поле разбора, которое становится значением признака
  @BuiltValueField(wireName: r'value_field')
  String get valueField;

  FeatureSpecAskHotelier._();

  factory FeatureSpecAskHotelier([void updates(FeatureSpecAskHotelierBuilder b)]) = _$FeatureSpecAskHotelier;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(FeatureSpecAskHotelierBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<FeatureSpecAskHotelier> get serializer => _$FeatureSpecAskHotelierSerializer();
}

class _$FeatureSpecAskHotelierSerializer implements PrimitiveSerializer<FeatureSpecAskHotelier> {
  @override
  final Iterable<Type> types = const [FeatureSpecAskHotelier, _$FeatureSpecAskHotelier];

  @override
  final String wireName = r'FeatureSpecAskHotelier';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    FeatureSpecAskHotelier object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'template_ru';
    yield serializers.serialize(
      object.templateRu,
      specifiedType: const FullType(String),
    );
    if (object.fields != null) {
      yield r'fields';
      yield serializers.serialize(
        object.fields,
        specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
      );
    }
    yield r'value_field';
    yield serializers.serialize(
      object.valueField,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    FeatureSpecAskHotelier object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required FeatureSpecAskHotelierBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'template_ru':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.templateRu = valueDes;
          break;
        case r'fields':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltMap, [FullType(String), FullType(String)]),
          ) as BuiltMap<String, String>;
          result.fields.replace(valueDes);
          break;
        case r'value_field':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.valueField = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  FeatureSpecAskHotelier deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = FeatureSpecAskHotelierBuilder();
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

