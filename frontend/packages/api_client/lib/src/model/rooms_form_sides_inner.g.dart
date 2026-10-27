// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'rooms_form_sides_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_N =
    const RoomsFormSidesInnerFacadeSideEnum._('N');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_NE =
    const RoomsFormSidesInnerFacadeSideEnum._('NE');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_E =
    const RoomsFormSidesInnerFacadeSideEnum._('E');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_SE =
    const RoomsFormSidesInnerFacadeSideEnum._('SE');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_S =
    const RoomsFormSidesInnerFacadeSideEnum._('S');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_SW =
    const RoomsFormSidesInnerFacadeSideEnum._('SW');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_W =
    const RoomsFormSidesInnerFacadeSideEnum._('W');
const RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnum_NW =
    const RoomsFormSidesInnerFacadeSideEnum._('NW');

RoomsFormSidesInnerFacadeSideEnum _$roomsFormSidesInnerFacadeSideEnumValueOf(
    String name) {
  switch (name) {
    case 'N':
      return _$roomsFormSidesInnerFacadeSideEnum_N;
    case 'NE':
      return _$roomsFormSidesInnerFacadeSideEnum_NE;
    case 'E':
      return _$roomsFormSidesInnerFacadeSideEnum_E;
    case 'SE':
      return _$roomsFormSidesInnerFacadeSideEnum_SE;
    case 'S':
      return _$roomsFormSidesInnerFacadeSideEnum_S;
    case 'SW':
      return _$roomsFormSidesInnerFacadeSideEnum_SW;
    case 'W':
      return _$roomsFormSidesInnerFacadeSideEnum_W;
    case 'NW':
      return _$roomsFormSidesInnerFacadeSideEnum_NW;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<RoomsFormSidesInnerFacadeSideEnum>
    _$roomsFormSidesInnerFacadeSideEnumValues = BuiltSet<
        RoomsFormSidesInnerFacadeSideEnum>(const <RoomsFormSidesInnerFacadeSideEnum>[
  _$roomsFormSidesInnerFacadeSideEnum_N,
  _$roomsFormSidesInnerFacadeSideEnum_NE,
  _$roomsFormSidesInnerFacadeSideEnum_E,
  _$roomsFormSidesInnerFacadeSideEnum_SE,
  _$roomsFormSidesInnerFacadeSideEnum_S,
  _$roomsFormSidesInnerFacadeSideEnum_SW,
  _$roomsFormSidesInnerFacadeSideEnum_W,
  _$roomsFormSidesInnerFacadeSideEnum_NW,
]);

Serializer<RoomsFormSidesInnerFacadeSideEnum>
    _$roomsFormSidesInnerFacadeSideEnumSerializer =
    _$RoomsFormSidesInnerFacadeSideEnumSerializer();

class _$RoomsFormSidesInnerFacadeSideEnumSerializer
    implements PrimitiveSerializer<RoomsFormSidesInnerFacadeSideEnum> {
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
  final Iterable<Type> types = const <Type>[RoomsFormSidesInnerFacadeSideEnum];
  @override
  final String wireName = 'RoomsFormSidesInnerFacadeSideEnum';

  @override
  Object serialize(
          Serializers serializers, RoomsFormSidesInnerFacadeSideEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  RoomsFormSidesInnerFacadeSideEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      RoomsFormSidesInnerFacadeSideEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$RoomsFormSidesInner extends RoomsFormSidesInner {
  @override
  final RoomsFormSidesInnerFacadeSideEnum facadeSide;
  @override
  final String? rooms;

  factory _$RoomsFormSidesInner(
          [void Function(RoomsFormSidesInnerBuilder)? updates]) =>
      (RoomsFormSidesInnerBuilder()..update(updates))._build();

  _$RoomsFormSidesInner._({required this.facadeSide, this.rooms}) : super._();
  @override
  RoomsFormSidesInner rebuild(
          void Function(RoomsFormSidesInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomsFormSidesInnerBuilder toBuilder() =>
      RoomsFormSidesInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomsFormSidesInner &&
        facadeSide == other.facadeSide &&
        rooms == other.rooms;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, facadeSide.hashCode);
    _$hash = $jc(_$hash, rooms.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomsFormSidesInner')
          ..add('facadeSide', facadeSide)
          ..add('rooms', rooms))
        .toString();
  }
}

class RoomsFormSidesInnerBuilder
    implements Builder<RoomsFormSidesInner, RoomsFormSidesInnerBuilder> {
  _$RoomsFormSidesInner? _$v;

  RoomsFormSidesInnerFacadeSideEnum? _facadeSide;
  RoomsFormSidesInnerFacadeSideEnum? get facadeSide => _$this._facadeSide;
  set facadeSide(RoomsFormSidesInnerFacadeSideEnum? facadeSide) =>
      _$this._facadeSide = facadeSide;

  String? _rooms;
  String? get rooms => _$this._rooms;
  set rooms(String? rooms) => _$this._rooms = rooms;

  RoomsFormSidesInnerBuilder() {
    RoomsFormSidesInner._defaults(this);
  }

  RoomsFormSidesInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _facadeSide = $v.facadeSide;
      _rooms = $v.rooms;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomsFormSidesInner other) {
    _$v = other as _$RoomsFormSidesInner;
  }

  @override
  void update(void Function(RoomsFormSidesInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomsFormSidesInner build() => _build();

  _$RoomsFormSidesInner _build() {
    final _$result = _$v ??
        _$RoomsFormSidesInner._(
          facadeSide: BuiltValueNullFieldError.checkNotNull(
              facadeSide, r'RoomsFormSidesInner', 'facadeSide'),
          rooms: rooms,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
