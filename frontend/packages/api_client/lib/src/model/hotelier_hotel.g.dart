// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotelier_hotel.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelierHotel extends HotelierHotel {
  @override
  final HotelSummary hotel;
  @override
  final int openQuestions;
  @override
  final int conflicts;

  factory _$HotelierHotel([void Function(HotelierHotelBuilder)? updates]) =>
      (HotelierHotelBuilder()..update(updates))._build();

  _$HotelierHotel._(
      {required this.hotel,
      required this.openQuestions,
      required this.conflicts})
      : super._();
  @override
  HotelierHotel rebuild(void Function(HotelierHotelBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelierHotelBuilder toBuilder() => HotelierHotelBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelierHotel &&
        hotel == other.hotel &&
        openQuestions == other.openQuestions &&
        conflicts == other.conflicts;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotel.hashCode);
    _$hash = $jc(_$hash, openQuestions.hashCode);
    _$hash = $jc(_$hash, conflicts.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelierHotel')
          ..add('hotel', hotel)
          ..add('openQuestions', openQuestions)
          ..add('conflicts', conflicts))
        .toString();
  }
}

class HotelierHotelBuilder
    implements Builder<HotelierHotel, HotelierHotelBuilder> {
  _$HotelierHotel? _$v;

  HotelSummaryBuilder? _hotel;
  HotelSummaryBuilder get hotel => _$this._hotel ??= HotelSummaryBuilder();
  set hotel(HotelSummaryBuilder? hotel) => _$this._hotel = hotel;

  int? _openQuestions;
  int? get openQuestions => _$this._openQuestions;
  set openQuestions(int? openQuestions) =>
      _$this._openQuestions = openQuestions;

  int? _conflicts;
  int? get conflicts => _$this._conflicts;
  set conflicts(int? conflicts) => _$this._conflicts = conflicts;

  HotelierHotelBuilder() {
    HotelierHotel._defaults(this);
  }

  HotelierHotelBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotel = $v.hotel.toBuilder();
      _openQuestions = $v.openQuestions;
      _conflicts = $v.conflicts;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelierHotel other) {
    _$v = other as _$HotelierHotel;
  }

  @override
  void update(void Function(HotelierHotelBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelierHotel build() => _build();

  _$HotelierHotel _build() {
    _$HotelierHotel _$result;
    try {
      _$result = _$v ??
          _$HotelierHotel._(
            hotel: hotel.build(),
            openQuestions: BuiltValueNullFieldError.checkNotNull(
                openQuestions, r'HotelierHotel', 'openQuestions'),
            conflicts: BuiltValueNullFieldError.checkNotNull(
                conflicts, r'HotelierHotel', 'conflicts'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotel';
        hotel.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelierHotel', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
