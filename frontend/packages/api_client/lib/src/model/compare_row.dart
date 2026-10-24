//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:odin_api/src/model/compare_row_cells_inner.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'compare_row.g.dart';

/// CompareRow
///
/// Properties:
/// * [featureCode] 
/// * [title] 
/// * [valueUnit] 
/// * [differs] 
/// * [cells] - По одной ячейке на отель, в порядке hotels
@BuiltValue()
abstract class CompareRow implements Built<CompareRow, CompareRowBuilder> {
  @BuiltValueField(wireName: r'feature_code')
  String get featureCode;

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'value_unit')
  String? get valueUnit;

  @BuiltValueField(wireName: r'differs')
  bool get differs;

  /// По одной ячейке на отель, в порядке hotels
  @BuiltValueField(wireName: r'cells')
  BuiltList<CompareRowCellsInner> get cells;

  CompareRow._();

  factory CompareRow([void updates(CompareRowBuilder b)]) = _$CompareRow;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(CompareRowBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<CompareRow> get serializer => _$CompareRowSerializer();
}

class _$CompareRowSerializer implements PrimitiveSerializer<CompareRow> {
  @override
  final Iterable<Type> types = const [CompareRow, _$CompareRow];

  @override
  final String wireName = r'CompareRow';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    CompareRow object, {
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
    if (object.valueUnit != null) {
      yield r'value_unit';
      yield serializers.serialize(
        object.valueUnit,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'differs';
    yield serializers.serialize(
      object.differs,
      specifiedType: const FullType(bool),
    );
    yield r'cells';
    yield serializers.serialize(
      object.cells,
      specifiedType: const FullType(BuiltList, [FullType(CompareRowCellsInner)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    CompareRow object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required CompareRowBuilder result,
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
        case r'value_unit':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.valueUnit = valueDes;
          break;
        case r'differs':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.differs = valueDes;
          break;
        case r'cells':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(CompareRowCellsInner)]),
          ) as BuiltList<CompareRowCellsInner>;
          result.cells.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  CompareRow deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = CompareRowBuilder();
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

