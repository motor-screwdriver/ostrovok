// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'unit.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const UnitLevelEnum _$unitLevelEnum_hotel = const UnitLevelEnum._('hotel');
const UnitLevelEnum _$unitLevelEnum_facade = const UnitLevelEnum._('facade');
const UnitLevelEnum _$unitLevelEnum_floorBand =
    const UnitLevelEnum._('floorBand');
const UnitLevelEnum _$unitLevelEnum_room = const UnitLevelEnum._('room');

UnitLevelEnum _$unitLevelEnumValueOf(String name) {
  switch (name) {
    case 'hotel':
      return _$unitLevelEnum_hotel;
    case 'facade':
      return _$unitLevelEnum_facade;
    case 'floorBand':
      return _$unitLevelEnum_floorBand;
    case 'room':
      return _$unitLevelEnum_room;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<UnitLevelEnum> _$unitLevelEnumValues =
    BuiltSet<UnitLevelEnum>(const <UnitLevelEnum>[
  _$unitLevelEnum_hotel,
  _$unitLevelEnum_facade,
  _$unitLevelEnum_floorBand,
  _$unitLevelEnum_room,
]);

const UnitFacadeSideEnum _$unitFacadeSideEnum_N =
    const UnitFacadeSideEnum._('N');
const UnitFacadeSideEnum _$unitFacadeSideEnum_NE =
    const UnitFacadeSideEnum._('NE');
const UnitFacadeSideEnum _$unitFacadeSideEnum_E =
    const UnitFacadeSideEnum._('E');
const UnitFacadeSideEnum _$unitFacadeSideEnum_SE =
    const UnitFacadeSideEnum._('SE');
const UnitFacadeSideEnum _$unitFacadeSideEnum_S =
    const UnitFacadeSideEnum._('S');
const UnitFacadeSideEnum _$unitFacadeSideEnum_SW =
    const UnitFacadeSideEnum._('SW');
const UnitFacadeSideEnum _$unitFacadeSideEnum_W =
    const UnitFacadeSideEnum._('W');
const UnitFacadeSideEnum _$unitFacadeSideEnum_NW =
    const UnitFacadeSideEnum._('NW');

UnitFacadeSideEnum _$unitFacadeSideEnumValueOf(String name) {
  switch (name) {
    case 'N':
      return _$unitFacadeSideEnum_N;
    case 'NE':
      return _$unitFacadeSideEnum_NE;
    case 'E':
      return _$unitFacadeSideEnum_E;
    case 'SE':
      return _$unitFacadeSideEnum_SE;
    case 'S':
      return _$unitFacadeSideEnum_S;
    case 'SW':
      return _$unitFacadeSideEnum_SW;
    case 'W':
      return _$unitFacadeSideEnum_W;
    case 'NW':
      return _$unitFacadeSideEnum_NW;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<UnitFacadeSideEnum> _$unitFacadeSideEnumValues =
    BuiltSet<UnitFacadeSideEnum>(const <UnitFacadeSideEnum>[
  _$unitFacadeSideEnum_N,
  _$unitFacadeSideEnum_NE,
  _$unitFacadeSideEnum_E,
  _$unitFacadeSideEnum_SE,
  _$unitFacadeSideEnum_S,
  _$unitFacadeSideEnum_SW,
  _$unitFacadeSideEnum_W,
  _$unitFacadeSideEnum_NW,
]);

Serializer<UnitLevelEnum> _$unitLevelEnumSerializer =
    _$UnitLevelEnumSerializer();
Serializer<UnitFacadeSideEnum> _$unitFacadeSideEnumSerializer =
    _$UnitFacadeSideEnumSerializer();

class _$UnitLevelEnumSerializer implements PrimitiveSerializer<UnitLevelEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'hotel': 'hotel',
    'facade': 'facade',
    'floorBand': 'floor_band',
    'room': 'room',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'hotel': 'hotel',
    'facade': 'facade',
    'floor_band': 'floorBand',
    'room': 'room',
  };

  @override
  final Iterable<Type> types = const <Type>[UnitLevelEnum];
  @override
  final String wireName = 'UnitLevelEnum';

  @override
  Object serialize(Serializers serializers, UnitLevelEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  UnitLevelEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      UnitLevelEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$UnitFacadeSideEnumSerializer
    implements PrimitiveSerializer<UnitFacadeSideEnum> {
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
  final Iterable<Type> types = const <Type>[UnitFacadeSideEnum];
  @override
  final String wireName = 'UnitFacadeSideEnum';

  @override
  Object serialize(Serializers serializers, UnitFacadeSideEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  UnitFacadeSideEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      UnitFacadeSideEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Unit extends Unit {
  @override
  final String id;
  @override
  final UnitLevelEnum level;
  @override
  final String label;
  @override
  final UnitFacadeSideEnum? facadeSide;
  @override
  final num? azimuthDeg;
  @override
  final int? floorFrom;
  @override
  final int? floorTo;

  factory _$Unit([void Function(UnitBuilder)? updates]) =>
      (UnitBuilder()..update(updates))._build();

  _$Unit._(
      {required this.id,
      required this.level,
      required this.label,
      this.facadeSide,
      this.azimuthDeg,
      this.floorFrom,
      this.floorTo})
      : super._();
  @override
  Unit rebuild(void Function(UnitBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  UnitBuilder toBuilder() => UnitBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Unit &&
        id == other.id &&
        level == other.level &&
        label == other.label &&
        facadeSide == other.facadeSide &&
        azimuthDeg == other.azimuthDeg &&
        floorFrom == other.floorFrom &&
        floorTo == other.floorTo;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, level.hashCode);
    _$hash = $jc(_$hash, label.hashCode);
    _$hash = $jc(_$hash, facadeSide.hashCode);
    _$hash = $jc(_$hash, azimuthDeg.hashCode);
    _$hash = $jc(_$hash, floorFrom.hashCode);
    _$hash = $jc(_$hash, floorTo.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Unit')
          ..add('id', id)
          ..add('level', level)
          ..add('label', label)
          ..add('facadeSide', facadeSide)
          ..add('azimuthDeg', azimuthDeg)
          ..add('floorFrom', floorFrom)
          ..add('floorTo', floorTo))
        .toString();
  }
}

class UnitBuilder implements Builder<Unit, UnitBuilder> {
  _$Unit? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  UnitLevelEnum? _level;
  UnitLevelEnum? get level => _$this._level;
  set level(UnitLevelEnum? level) => _$this._level = level;

  String? _label;
  String? get label => _$this._label;
  set label(String? label) => _$this._label = label;

  UnitFacadeSideEnum? _facadeSide;
  UnitFacadeSideEnum? get facadeSide => _$this._facadeSide;
  set facadeSide(UnitFacadeSideEnum? facadeSide) =>
      _$this._facadeSide = facadeSide;

  num? _azimuthDeg;
  num? get azimuthDeg => _$this._azimuthDeg;
  set azimuthDeg(num? azimuthDeg) => _$this._azimuthDeg = azimuthDeg;

  int? _floorFrom;
  int? get floorFrom => _$this._floorFrom;
  set floorFrom(int? floorFrom) => _$this._floorFrom = floorFrom;

  int? _floorTo;
  int? get floorTo => _$this._floorTo;
  set floorTo(int? floorTo) => _$this._floorTo = floorTo;

  UnitBuilder() {
    Unit._defaults(this);
  }

  UnitBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _level = $v.level;
      _label = $v.label;
      _facadeSide = $v.facadeSide;
      _azimuthDeg = $v.azimuthDeg;
      _floorFrom = $v.floorFrom;
      _floorTo = $v.floorTo;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Unit other) {
    _$v = other as _$Unit;
  }

  @override
  void update(void Function(UnitBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Unit build() => _build();

  _$Unit _build() {
    final _$result = _$v ??
        _$Unit._(
          id: BuiltValueNullFieldError.checkNotNull(id, r'Unit', 'id'),
          level: BuiltValueNullFieldError.checkNotNull(level, r'Unit', 'level'),
          label: BuiltValueNullFieldError.checkNotNull(label, r'Unit', 'label'),
          facadeSide: facadeSide,
          azimuthDeg: azimuthDeg,
          floorFrom: floorFrom,
          floorTo: floorTo,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
