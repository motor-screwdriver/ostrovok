// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'room_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const RoomRequestSideEnum _$roomRequestSideEnum_N =
    const RoomRequestSideEnum._('N');
const RoomRequestSideEnum _$roomRequestSideEnum_NE =
    const RoomRequestSideEnum._('NE');
const RoomRequestSideEnum _$roomRequestSideEnum_E =
    const RoomRequestSideEnum._('E');
const RoomRequestSideEnum _$roomRequestSideEnum_SE =
    const RoomRequestSideEnum._('SE');
const RoomRequestSideEnum _$roomRequestSideEnum_S =
    const RoomRequestSideEnum._('S');
const RoomRequestSideEnum _$roomRequestSideEnum_SW =
    const RoomRequestSideEnum._('SW');
const RoomRequestSideEnum _$roomRequestSideEnum_W =
    const RoomRequestSideEnum._('W');
const RoomRequestSideEnum _$roomRequestSideEnum_NW =
    const RoomRequestSideEnum._('NW');

RoomRequestSideEnum _$roomRequestSideEnumValueOf(String name) {
  switch (name) {
    case 'N':
      return _$roomRequestSideEnum_N;
    case 'NE':
      return _$roomRequestSideEnum_NE;
    case 'E':
      return _$roomRequestSideEnum_E;
    case 'SE':
      return _$roomRequestSideEnum_SE;
    case 'S':
      return _$roomRequestSideEnum_S;
    case 'SW':
      return _$roomRequestSideEnum_SW;
    case 'W':
      return _$roomRequestSideEnum_W;
    case 'NW':
      return _$roomRequestSideEnum_NW;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<RoomRequestSideEnum> _$roomRequestSideEnumValues =
    BuiltSet<RoomRequestSideEnum>(const <RoomRequestSideEnum>[
  _$roomRequestSideEnum_N,
  _$roomRequestSideEnum_NE,
  _$roomRequestSideEnum_E,
  _$roomRequestSideEnum_SE,
  _$roomRequestSideEnum_S,
  _$roomRequestSideEnum_SW,
  _$roomRequestSideEnum_W,
  _$roomRequestSideEnum_NW,
]);

Serializer<RoomRequestSideEnum> _$roomRequestSideEnumSerializer =
    _$RoomRequestSideEnumSerializer();

class _$RoomRequestSideEnumSerializer
    implements PrimitiveSerializer<RoomRequestSideEnum> {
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
  final Iterable<Type> types = const <Type>[RoomRequestSideEnum];
  @override
  final String wireName = 'RoomRequestSideEnum';

  @override
  Object serialize(Serializers serializers, RoomRequestSideEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  RoomRequestSideEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      RoomRequestSideEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$RoomRequest extends RoomRequest {
  @override
  final bool available;
  @override
  final RoomRequestSideEnum? side;
  @override
  final num? azimuthDeg;
  @override
  final int? minFloor;
  @override
  final BuiltList<RoomRequestWishesInner> wishes;
  @override
  final BuiltList<String> missing;
  @override
  final BuiltMap<String, String> texts;

  factory _$RoomRequest([void Function(RoomRequestBuilder)? updates]) =>
      (RoomRequestBuilder()..update(updates))._build();

  _$RoomRequest._(
      {required this.available,
      this.side,
      this.azimuthDeg,
      this.minFloor,
      required this.wishes,
      required this.missing,
      required this.texts})
      : super._();
  @override
  RoomRequest rebuild(void Function(RoomRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomRequestBuilder toBuilder() => RoomRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomRequest &&
        available == other.available &&
        side == other.side &&
        azimuthDeg == other.azimuthDeg &&
        minFloor == other.minFloor &&
        wishes == other.wishes &&
        missing == other.missing &&
        texts == other.texts;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, available.hashCode);
    _$hash = $jc(_$hash, side.hashCode);
    _$hash = $jc(_$hash, azimuthDeg.hashCode);
    _$hash = $jc(_$hash, minFloor.hashCode);
    _$hash = $jc(_$hash, wishes.hashCode);
    _$hash = $jc(_$hash, missing.hashCode);
    _$hash = $jc(_$hash, texts.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomRequest')
          ..add('available', available)
          ..add('side', side)
          ..add('azimuthDeg', azimuthDeg)
          ..add('minFloor', minFloor)
          ..add('wishes', wishes)
          ..add('missing', missing)
          ..add('texts', texts))
        .toString();
  }
}

class RoomRequestBuilder implements Builder<RoomRequest, RoomRequestBuilder> {
  _$RoomRequest? _$v;

  bool? _available;
  bool? get available => _$this._available;
  set available(bool? available) => _$this._available = available;

  RoomRequestSideEnum? _side;
  RoomRequestSideEnum? get side => _$this._side;
  set side(RoomRequestSideEnum? side) => _$this._side = side;

  num? _azimuthDeg;
  num? get azimuthDeg => _$this._azimuthDeg;
  set azimuthDeg(num? azimuthDeg) => _$this._azimuthDeg = azimuthDeg;

  int? _minFloor;
  int? get minFloor => _$this._minFloor;
  set minFloor(int? minFloor) => _$this._minFloor = minFloor;

  ListBuilder<RoomRequestWishesInner>? _wishes;
  ListBuilder<RoomRequestWishesInner> get wishes =>
      _$this._wishes ??= ListBuilder<RoomRequestWishesInner>();
  set wishes(ListBuilder<RoomRequestWishesInner>? wishes) =>
      _$this._wishes = wishes;

  ListBuilder<String>? _missing;
  ListBuilder<String> get missing => _$this._missing ??= ListBuilder<String>();
  set missing(ListBuilder<String>? missing) => _$this._missing = missing;

  MapBuilder<String, String>? _texts;
  MapBuilder<String, String> get texts =>
      _$this._texts ??= MapBuilder<String, String>();
  set texts(MapBuilder<String, String>? texts) => _$this._texts = texts;

  RoomRequestBuilder() {
    RoomRequest._defaults(this);
  }

  RoomRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _available = $v.available;
      _side = $v.side;
      _azimuthDeg = $v.azimuthDeg;
      _minFloor = $v.minFloor;
      _wishes = $v.wishes.toBuilder();
      _missing = $v.missing.toBuilder();
      _texts = $v.texts.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomRequest other) {
    _$v = other as _$RoomRequest;
  }

  @override
  void update(void Function(RoomRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomRequest build() => _build();

  _$RoomRequest _build() {
    _$RoomRequest _$result;
    try {
      _$result = _$v ??
          _$RoomRequest._(
            available: BuiltValueNullFieldError.checkNotNull(
                available, r'RoomRequest', 'available'),
            side: side,
            azimuthDeg: azimuthDeg,
            minFloor: minFloor,
            wishes: wishes.build(),
            missing: missing.build(),
            texts: texts.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'wishes';
        wishes.build();
        _$failedField = 'missing';
        missing.build();
        _$failedField = 'texts';
        texts.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'RoomRequest', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
