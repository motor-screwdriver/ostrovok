//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:odin_api/src/model/rooms_form_sides_inner.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'rooms_form.g.dart';

/// RoomsForm
///
/// Properties:
/// * [sides] 
@BuiltValue()
abstract class RoomsForm implements Built<RoomsForm, RoomsFormBuilder> {
  @BuiltValueField(wireName: r'sides')
  BuiltList<RoomsFormSidesInner> get sides;

  RoomsForm._();

  factory RoomsForm([void updates(RoomsFormBuilder b)]) = _$RoomsForm;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(RoomsFormBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<RoomsForm> get serializer => _$RoomsFormSerializer();
}

class _$RoomsFormSerializer implements PrimitiveSerializer<RoomsForm> {
  @override
  final Iterable<Type> types = const [RoomsForm, _$RoomsForm];

  @override
  final String wireName = r'RoomsForm';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    RoomsForm object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'sides';
    yield serializers.serialize(
      object.sides,
      specifiedType: const FullType(BuiltList, [FullType(RoomsFormSidesInner)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    RoomsForm object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required RoomsFormBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'sides':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(RoomsFormSidesInner)]),
          ) as BuiltList<RoomsFormSidesInner>;
          result.sides.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  RoomsForm deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = RoomsFormBuilder();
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

