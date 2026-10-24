// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotel_summary.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelSummary extends HotelSummary {
  @override
  final String id;
  @override
  final String name;
  @override
  final num lat;
  @override
  final num lon;
  @override
  final String? address;
  @override
  final String? district;
  @override
  final String? photoUrl;
  @override
  final num? stars;

  factory _$HotelSummary([void Function(HotelSummaryBuilder)? updates]) =>
      (HotelSummaryBuilder()..update(updates))._build();

  _$HotelSummary._(
      {required this.id,
      required this.name,
      required this.lat,
      required this.lon,
      this.address,
      this.district,
      this.photoUrl,
      this.stars})
      : super._();
  @override
  HotelSummary rebuild(void Function(HotelSummaryBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelSummaryBuilder toBuilder() => HotelSummaryBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelSummary &&
        id == other.id &&
        name == other.name &&
        lat == other.lat &&
        lon == other.lon &&
        address == other.address &&
        district == other.district &&
        photoUrl == other.photoUrl &&
        stars == other.stars;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, name.hashCode);
    _$hash = $jc(_$hash, lat.hashCode);
    _$hash = $jc(_$hash, lon.hashCode);
    _$hash = $jc(_$hash, address.hashCode);
    _$hash = $jc(_$hash, district.hashCode);
    _$hash = $jc(_$hash, photoUrl.hashCode);
    _$hash = $jc(_$hash, stars.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelSummary')
          ..add('id', id)
          ..add('name', name)
          ..add('lat', lat)
          ..add('lon', lon)
          ..add('address', address)
          ..add('district', district)
          ..add('photoUrl', photoUrl)
          ..add('stars', stars))
        .toString();
  }
}

class HotelSummaryBuilder
    implements Builder<HotelSummary, HotelSummaryBuilder> {
  _$HotelSummary? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _name;
  String? get name => _$this._name;
  set name(String? name) => _$this._name = name;

  num? _lat;
  num? get lat => _$this._lat;
  set lat(num? lat) => _$this._lat = lat;

  num? _lon;
  num? get lon => _$this._lon;
  set lon(num? lon) => _$this._lon = lon;

  String? _address;
  String? get address => _$this._address;
  set address(String? address) => _$this._address = address;

  String? _district;
  String? get district => _$this._district;
  set district(String? district) => _$this._district = district;

  String? _photoUrl;
  String? get photoUrl => _$this._photoUrl;
  set photoUrl(String? photoUrl) => _$this._photoUrl = photoUrl;

  num? _stars;
  num? get stars => _$this._stars;
  set stars(num? stars) => _$this._stars = stars;

  HotelSummaryBuilder() {
    HotelSummary._defaults(this);
  }

  HotelSummaryBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _name = $v.name;
      _lat = $v.lat;
      _lon = $v.lon;
      _address = $v.address;
      _district = $v.district;
      _photoUrl = $v.photoUrl;
      _stars = $v.stars;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelSummary other) {
    _$v = other as _$HotelSummary;
  }

  @override
  void update(void Function(HotelSummaryBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelSummary build() => _build();

  _$HotelSummary _build() {
    final _$result = _$v ??
        _$HotelSummary._(
          id: BuiltValueNullFieldError.checkNotNull(id, r'HotelSummary', 'id'),
          name: BuiltValueNullFieldError.checkNotNull(
              name, r'HotelSummary', 'name'),
          lat: BuiltValueNullFieldError.checkNotNull(
              lat, r'HotelSummary', 'lat'),
          lon: BuiltValueNullFieldError.checkNotNull(
              lon, r'HotelSummary', 'lon'),
          address: address,
          district: district,
          photoUrl: photoUrl,
          stars: stars,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
