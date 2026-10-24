// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'unit_filter.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const UnitFilterSidesEnum _$unitFilterSidesEnum_N =
    const UnitFilterSidesEnum._('N');
const UnitFilterSidesEnum _$unitFilterSidesEnum_NE =
    const UnitFilterSidesEnum._('NE');
const UnitFilterSidesEnum _$unitFilterSidesEnum_E =
    const UnitFilterSidesEnum._('E');
const UnitFilterSidesEnum _$unitFilterSidesEnum_SE =
    const UnitFilterSidesEnum._('SE');
const UnitFilterSidesEnum _$unitFilterSidesEnum_S =
    const UnitFilterSidesEnum._('S');
const UnitFilterSidesEnum _$unitFilterSidesEnum_SW =
    const UnitFilterSidesEnum._('SW');
const UnitFilterSidesEnum _$unitFilterSidesEnum_W =
    const UnitFilterSidesEnum._('W');
const UnitFilterSidesEnum _$unitFilterSidesEnum_NW =
    const UnitFilterSidesEnum._('NW');

UnitFilterSidesEnum _$unitFilterSidesEnumValueOf(String name) {
  switch (name) {
    case 'N':
      return _$unitFilterSidesEnum_N;
    case 'NE':
      return _$unitFilterSidesEnum_NE;
    case 'E':
      return _$unitFilterSidesEnum_E;
    case 'SE':
      return _$unitFilterSidesEnum_SE;
    case 'S':
      return _$unitFilterSidesEnum_S;
    case 'SW':
      return _$unitFilterSidesEnum_SW;
    case 'W':
      return _$unitFilterSidesEnum_W;
    case 'NW':
      return _$unitFilterSidesEnum_NW;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<UnitFilterSidesEnum> _$unitFilterSidesEnumValues =
    BuiltSet<UnitFilterSidesEnum>(const <UnitFilterSidesEnum>[
  _$unitFilterSidesEnum_N,
  _$unitFilterSidesEnum_NE,
  _$unitFilterSidesEnum_E,
  _$unitFilterSidesEnum_SE,
  _$unitFilterSidesEnum_S,
  _$unitFilterSidesEnum_SW,
  _$unitFilterSidesEnum_W,
  _$unitFilterSidesEnum_NW,
]);

Serializer<UnitFilterSidesEnum> _$unitFilterSidesEnumSerializer =
    _$UnitFilterSidesEnumSerializer();

class _$UnitFilterSidesEnumSerializer
    implements PrimitiveSerializer<UnitFilterSidesEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'N': 'N',
    'NE': 'NE',
    'E': 'E',
    'SE': 'SE',
    'S': 'S',
    'SW': 'SW',
    'W': 'W',
    'NW': 'NW',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'N': 'N',
    'NE': 'NE',
    'E': 'E',
    'SE': 'SE',
    'S': 'S',
    'SW': 'SW',
    'W': 'W',
    'NW': 'NW',
  };

  @override
  final Iterable<Type> types = const <Type>[UnitFilterSidesEnum];
  @override
  final String wireName = 'UnitFilterSidesEnum';

  @override
  Object serialize(Serializers serializers, UnitFilterSidesEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  UnitFilterSidesEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      UnitFilterSidesEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$UnitFilter extends UnitFilter {
  @override
  final int? floorFrom;
  @override
  final int? floorTo;
  @override
  final BuiltList<UnitFilterSidesEnum>? sides;
  @override
  final String? sourceText;

  factory _$UnitFilter([void Function(UnitFilterBuilder)? updates]) =>
      (UnitFilterBuilder()..update(updates))._build();

  _$UnitFilter._({this.floorFrom, this.floorTo, this.sides, this.sourceText})
      : super._();
  @override
  UnitFilter rebuild(void Function(UnitFilterBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  UnitFilterBuilder toBuilder() => UnitFilterBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is UnitFilter &&
        floorFrom == other.floorFrom &&
        floorTo == other.floorTo &&
        sides == other.sides &&
        sourceText == other.sourceText;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, floorFrom.hashCode);
    _$hash = $jc(_$hash, floorTo.hashCode);
    _$hash = $jc(_$hash, sides.hashCode);
    _$hash = $jc(_$hash, sourceText.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'UnitFilter')
          ..add('floorFrom', floorFrom)
          ..add('floorTo', floorTo)
          ..add('sides', sides)
          ..add('sourceText', sourceText))
        .toString();
  }
}

class UnitFilterBuilder implements Builder<UnitFilter, UnitFilterBuilder> {
  _$UnitFilter? _$v;

  int? _floorFrom;
  int? get floorFrom => _$this._floorFrom;
  set floorFrom(int? floorFrom) => _$this._floorFrom = floorFrom;

  int? _floorTo;
  int? get floorTo => _$this._floorTo;
  set floorTo(int? floorTo) => _$this._floorTo = floorTo;

  ListBuilder<UnitFilterSidesEnum>? _sides;
  ListBuilder<UnitFilterSidesEnum> get sides =>
      _$this._sides ??= ListBuilder<UnitFilterSidesEnum>();
  set sides(ListBuilder<UnitFilterSidesEnum>? sides) => _$this._sides = sides;

  String? _sourceText;
  String? get sourceText => _$this._sourceText;
  set sourceText(String? sourceText) => _$this._sourceText = sourceText;

  UnitFilterBuilder() {
    UnitFilter._defaults(this);
  }

  UnitFilterBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _floorFrom = $v.floorFrom;
      _floorTo = $v.floorTo;
      _sides = $v.sides?.toBuilder();
      _sourceText = $v.sourceText;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(UnitFilter other) {
    _$v = other as _$UnitFilter;
  }

  @override
  void update(void Function(UnitFilterBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  UnitFilter build() => _build();

  _$UnitFilter _build() {
    _$UnitFilter _$result;
    try {
      _$result = _$v ??
          _$UnitFilter._(
            floorFrom: floorFrom,
            floorTo: floorTo,
            sides: _sides?.build(),
            sourceText: sourceText,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'sides';
        _sides?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'UnitFilter', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
