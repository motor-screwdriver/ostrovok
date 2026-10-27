//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'search_result_rooms.g.dart';

/// Номера, где выполнены все обязательные условия, которые есть у номеров (номер наследует значения своего фасада после ответа отельера «какие номера куда выходят»). Нет поля — у отеля нет номеров или таких условий.
///
/// Properties:
/// * [rooms] - Подходящие номера диапазонами: «501–510, 601»; пусто — ни один
/// * [count] 
/// * [total] - Сколько номеров отеля известно
@BuiltValue()
abstract class SearchResultRooms implements Built<SearchResultRooms, SearchResultRoomsBuilder> {
  /// Подходящие номера диапазонами: «501–510, 601»; пусто — ни один
  @BuiltValueField(wireName: r'rooms')
  String get rooms;

  @BuiltValueField(wireName: r'count')
  int get count;

  /// Сколько номеров отеля известно
  @BuiltValueField(wireName: r'total')
  int get total;

  SearchResultRooms._();

  factory SearchResultRooms([void updates(SearchResultRoomsBuilder b)]) = _$SearchResultRooms;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SearchResultRoomsBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SearchResultRooms> get serializer => _$SearchResultRoomsSerializer();
}

class _$SearchResultRoomsSerializer implements PrimitiveSerializer<SearchResultRooms> {
  @override
  final Iterable<Type> types = const [SearchResultRooms, _$SearchResultRooms];

  @override
  final String wireName = r'SearchResultRooms';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SearchResultRooms object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'rooms';
    yield serializers.serialize(
      object.rooms,
      specifiedType: const FullType(String),
    );
    yield r'count';
    yield serializers.serialize(
      object.count,
      specifiedType: const FullType(int),
    );
    yield r'total';
    yield serializers.serialize(
      object.total,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    SearchResultRooms object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SearchResultRoomsBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'rooms':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.rooms = valueDes;
          break;
        case r'count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.count = valueDes;
          break;
        case r'total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.total = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SearchResultRooms deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SearchResultRoomsBuilder();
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

