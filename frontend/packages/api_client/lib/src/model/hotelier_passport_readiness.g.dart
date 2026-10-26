// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotelier_passport_readiness.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelierPassportReadiness extends HotelierPassportReadiness {
  @override
  final int known;
  @override
  final int total;

  factory _$HotelierPassportReadiness(
          [void Function(HotelierPassportReadinessBuilder)? updates]) =>
      (HotelierPassportReadinessBuilder()..update(updates))._build();

  _$HotelierPassportReadiness._({required this.known, required this.total})
      : super._();
  @override
  HotelierPassportReadiness rebuild(
          void Function(HotelierPassportReadinessBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelierPassportReadinessBuilder toBuilder() =>
      HotelierPassportReadinessBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelierPassportReadiness &&
        known == other.known &&
        total == other.total;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, known.hashCode);
    _$hash = $jc(_$hash, total.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelierPassportReadiness')
          ..add('known', known)
          ..add('total', total))
        .toString();
  }
}

class HotelierPassportReadinessBuilder
    implements
        Builder<HotelierPassportReadiness, HotelierPassportReadinessBuilder> {
  _$HotelierPassportReadiness? _$v;

  int? _known;
  int? get known => _$this._known;
  set known(int? known) => _$this._known = known;

  int? _total;
  int? get total => _$this._total;
  set total(int? total) => _$this._total = total;

  HotelierPassportReadinessBuilder() {
    HotelierPassportReadiness._defaults(this);
  }

  HotelierPassportReadinessBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _known = $v.known;
      _total = $v.total;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelierPassportReadiness other) {
    _$v = other as _$HotelierPassportReadiness;
  }

  @override
  void update(void Function(HotelierPassportReadinessBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelierPassportReadiness build() => _build();

  _$HotelierPassportReadiness _build() {
    final _$result = _$v ??
        _$HotelierPassportReadiness._(
          known: BuiltValueNullFieldError.checkNotNull(
              known, r'HotelierPassportReadiness', 'known'),
          total: BuiltValueNullFieldError.checkNotNull(
              total, r'HotelierPassportReadiness', 'total'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
