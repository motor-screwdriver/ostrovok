// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'room_sides.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$RoomSides extends RoomSides {
  @override
  final String hotelId;
  @override
  final BuiltList<RoomSidesSidesInner> sides;

  factory _$RoomSides([void Function(RoomSidesBuilder)? updates]) =>
      (RoomSidesBuilder()..update(updates))._build();

  _$RoomSides._({required this.hotelId, required this.sides}) : super._();
  @override
  RoomSides rebuild(void Function(RoomSidesBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomSidesBuilder toBuilder() => RoomSidesBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomSides &&
        hotelId == other.hotelId &&
        sides == other.sides;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotelId.hashCode);
    _$hash = $jc(_$hash, sides.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomSides')
          ..add('hotelId', hotelId)
          ..add('sides', sides))
        .toString();
  }
}

class RoomSidesBuilder implements Builder<RoomSides, RoomSidesBuilder> {
  _$RoomSides? _$v;

  String? _hotelId;
  String? get hotelId => _$this._hotelId;
  set hotelId(String? hotelId) => _$this._hotelId = hotelId;

  ListBuilder<RoomSidesSidesInner>? _sides;
  ListBuilder<RoomSidesSidesInner> get sides =>
      _$this._sides ??= ListBuilder<RoomSidesSidesInner>();
  set sides(ListBuilder<RoomSidesSidesInner>? sides) => _$this._sides = sides;

  RoomSidesBuilder() {
    RoomSides._defaults(this);
  }

  RoomSidesBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotelId = $v.hotelId;
      _sides = $v.sides.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomSides other) {
    _$v = other as _$RoomSides;
  }

  @override
  void update(void Function(RoomSidesBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomSides build() => _build();

  _$RoomSides _build() {
    _$RoomSides _$result;
    try {
      _$result = _$v ??
          _$RoomSides._(
            hotelId: BuiltValueNullFieldError.checkNotNull(
                hotelId, r'RoomSides', 'hotelId'),
            sides: sides.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'sides';
        sides.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'RoomSides', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
