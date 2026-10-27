// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'room_sides_sides_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$RoomSidesSidesInner extends RoomSidesSidesInner {
  @override
  final String unitId;
  @override
  final String facadeSide;
  @override
  final String label;
  @override
  final num? azimuthDeg;
  @override
  final String? rooms;
  @override
  final int roomsCount;

  factory _$RoomSidesSidesInner(
          [void Function(RoomSidesSidesInnerBuilder)? updates]) =>
      (RoomSidesSidesInnerBuilder()..update(updates))._build();

  _$RoomSidesSidesInner._(
      {required this.unitId,
      required this.facadeSide,
      required this.label,
      this.azimuthDeg,
      this.rooms,
      required this.roomsCount})
      : super._();
  @override
  RoomSidesSidesInner rebuild(
          void Function(RoomSidesSidesInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomSidesSidesInnerBuilder toBuilder() =>
      RoomSidesSidesInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomSidesSidesInner &&
        unitId == other.unitId &&
        facadeSide == other.facadeSide &&
        label == other.label &&
        azimuthDeg == other.azimuthDeg &&
        rooms == other.rooms &&
        roomsCount == other.roomsCount;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, facadeSide.hashCode);
    _$hash = $jc(_$hash, label.hashCode);
    _$hash = $jc(_$hash, azimuthDeg.hashCode);
    _$hash = $jc(_$hash, rooms.hashCode);
    _$hash = $jc(_$hash, roomsCount.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomSidesSidesInner')
          ..add('unitId', unitId)
          ..add('facadeSide', facadeSide)
          ..add('label', label)
          ..add('azimuthDeg', azimuthDeg)
          ..add('rooms', rooms)
          ..add('roomsCount', roomsCount))
        .toString();
  }
}

class RoomSidesSidesInnerBuilder
    implements Builder<RoomSidesSidesInner, RoomSidesSidesInnerBuilder> {
  _$RoomSidesSidesInner? _$v;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(String? unitId) => _$this._unitId = unitId;

  String? _facadeSide;
  String? get facadeSide => _$this._facadeSide;
  set facadeSide(String? facadeSide) => _$this._facadeSide = facadeSide;

  String? _label;
  String? get label => _$this._label;
  set label(String? label) => _$this._label = label;

  num? _azimuthDeg;
  num? get azimuthDeg => _$this._azimuthDeg;
  set azimuthDeg(num? azimuthDeg) => _$this._azimuthDeg = azimuthDeg;

  String? _rooms;
  String? get rooms => _$this._rooms;
  set rooms(String? rooms) => _$this._rooms = rooms;

  int? _roomsCount;
  int? get roomsCount => _$this._roomsCount;
  set roomsCount(int? roomsCount) => _$this._roomsCount = roomsCount;

  RoomSidesSidesInnerBuilder() {
    RoomSidesSidesInner._defaults(this);
  }

  RoomSidesSidesInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _unitId = $v.unitId;
      _facadeSide = $v.facadeSide;
      _label = $v.label;
      _azimuthDeg = $v.azimuthDeg;
      _rooms = $v.rooms;
      _roomsCount = $v.roomsCount;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomSidesSidesInner other) {
    _$v = other as _$RoomSidesSidesInner;
  }

  @override
  void update(void Function(RoomSidesSidesInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomSidesSidesInner build() => _build();

  _$RoomSidesSidesInner _build() {
    final _$result = _$v ??
        _$RoomSidesSidesInner._(
          unitId: BuiltValueNullFieldError.checkNotNull(
              unitId, r'RoomSidesSidesInner', 'unitId'),
          facadeSide: BuiltValueNullFieldError.checkNotNull(
              facadeSide, r'RoomSidesSidesInner', 'facadeSide'),
          label: BuiltValueNullFieldError.checkNotNull(
              label, r'RoomSidesSidesInner', 'label'),
          azimuthDeg: azimuthDeg,
          rooms: rooms,
          roomsCount: BuiltValueNullFieldError.checkNotNull(
              roomsCount, r'RoomSidesSidesInner', 'roomsCount'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
