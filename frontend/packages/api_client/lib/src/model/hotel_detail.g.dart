// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotel_detail.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelDetail extends HotelDetail {
  @override
  final HotelSummary hotel;
  @override
  final String? website;
  @override
  final BuiltList<Unit> units;
  @override
  final BuiltList<FeatureValueView> features;
  @override
  final BuiltList<Media> media;
  @override
  final BuiltList<BuiltMap<String, JsonObject?>> sources;

  factory _$HotelDetail([void Function(HotelDetailBuilder)? updates]) =>
      (HotelDetailBuilder()..update(updates))._build();

  _$HotelDetail._(
      {required this.hotel,
      this.website,
      required this.units,
      required this.features,
      required this.media,
      required this.sources})
      : super._();
  @override
  HotelDetail rebuild(void Function(HotelDetailBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelDetailBuilder toBuilder() => HotelDetailBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelDetail &&
        hotel == other.hotel &&
        website == other.website &&
        units == other.units &&
        features == other.features &&
        media == other.media &&
        sources == other.sources;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotel.hashCode);
    _$hash = $jc(_$hash, website.hashCode);
    _$hash = $jc(_$hash, units.hashCode);
    _$hash = $jc(_$hash, features.hashCode);
    _$hash = $jc(_$hash, media.hashCode);
    _$hash = $jc(_$hash, sources.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelDetail')
          ..add('hotel', hotel)
          ..add('website', website)
          ..add('units', units)
          ..add('features', features)
          ..add('media', media)
          ..add('sources', sources))
        .toString();
  }
}

class HotelDetailBuilder implements Builder<HotelDetail, HotelDetailBuilder> {
  _$HotelDetail? _$v;

  HotelSummaryBuilder? _hotel;
  HotelSummaryBuilder get hotel => _$this._hotel ??= HotelSummaryBuilder();
  set hotel(HotelSummaryBuilder? hotel) => _$this._hotel = hotel;

  String? _website;
  String? get website => _$this._website;
  set website(String? website) => _$this._website = website;

  ListBuilder<Unit>? _units;
  ListBuilder<Unit> get units => _$this._units ??= ListBuilder<Unit>();
  set units(ListBuilder<Unit>? units) => _$this._units = units;

  ListBuilder<FeatureValueView>? _features;
  ListBuilder<FeatureValueView> get features =>
      _$this._features ??= ListBuilder<FeatureValueView>();
  set features(ListBuilder<FeatureValueView>? features) =>
      _$this._features = features;

  ListBuilder<Media>? _media;
  ListBuilder<Media> get media => _$this._media ??= ListBuilder<Media>();
  set media(ListBuilder<Media>? media) => _$this._media = media;

  ListBuilder<BuiltMap<String, JsonObject?>>? _sources;
  ListBuilder<BuiltMap<String, JsonObject?>> get sources =>
      _$this._sources ??= ListBuilder<BuiltMap<String, JsonObject?>>();
  set sources(ListBuilder<BuiltMap<String, JsonObject?>>? sources) =>
      _$this._sources = sources;

  HotelDetailBuilder() {
    HotelDetail._defaults(this);
  }

  HotelDetailBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotel = $v.hotel.toBuilder();
      _website = $v.website;
      _units = $v.units.toBuilder();
      _features = $v.features.toBuilder();
      _media = $v.media.toBuilder();
      _sources = $v.sources.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelDetail other) {
    _$v = other as _$HotelDetail;
  }

  @override
  void update(void Function(HotelDetailBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelDetail build() => _build();

  _$HotelDetail _build() {
    _$HotelDetail _$result;
    try {
      _$result = _$v ??
          _$HotelDetail._(
            hotel: hotel.build(),
            website: website,
            units: units.build(),
            features: features.build(),
            media: media.build(),
            sources: sources.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotel';
        hotel.build();

        _$failedField = 'units';
        units.build();
        _$failedField = 'features';
        features.build();
        _$failedField = 'media';
        media.build();
        _$failedField = 'sources';
        sources.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelDetail', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
