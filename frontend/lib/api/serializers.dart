import 'package:built_collection/built_collection.dart';
import 'package:built_value/serializer.dart';
import 'package:odin_api/odin_api.dart';

/// Сериализаторы сгенерированного клиента + плагин, выкидывающий null из свободных объектов.
///
/// dart-dio/built_value описывает `details`, `params`, `context`, `parsed` как
/// `BuiltMap<String, JsonObject?>`, но BuiltMap не принимает null-значения, а бэкенд их шлёт
/// (`{"from_floor": null}`). Отсутствующий ключ и null для UI равнозначны.
final Serializers odinSerializers =
    (standardSerializers.toBuilder()..addPlugin(_DropNullMapValues())).build();

class _DropNullMapValues implements SerializerPlugin {
  @override
  Object? beforeDeserialize(Object? object, FullType specifiedType) {
    if (specifiedType.root != BuiltMap) return object;
    if (object is Map) {
      return {
        for (final e in object.entries)
          if (e.value != null) e.key: e.value,
      };
    }
    if (object is List) {
      return [
        for (var i = 0; i + 1 < object.length; i += 2)
          if (object[i + 1] != null) ...[object[i], object[i + 1]],
      ];
    }
    return object;
  }

  @override
  Object? afterDeserialize(Object? object, FullType specifiedType) => object;

  @override
  Object? beforeSerialize(Object? object, FullType specifiedType) => object;

  @override
  Object? afterSerialize(Object? object, FullType specifiedType) => object;
}
