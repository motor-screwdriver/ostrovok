// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'compare_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$CompareResponse extends CompareResponse {
  @override
  final BuiltList<HotelSummary> hotels;
  @override
  final BuiltList<CompareRow> rows;

  factory _$CompareResponse([void Function(CompareResponseBuilder)? updates]) =>
      (CompareResponseBuilder()..update(updates))._build();

  _$CompareResponse._({required this.hotels, required this.rows}) : super._();
  @override
  CompareResponse rebuild(void Function(CompareResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  CompareResponseBuilder toBuilder() => CompareResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is CompareResponse &&
        hotels == other.hotels &&
        rows == other.rows;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotels.hashCode);
    _$hash = $jc(_$hash, rows.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'CompareResponse')
          ..add('hotels', hotels)
          ..add('rows', rows))
        .toString();
  }
}

class CompareResponseBuilder
    implements Builder<CompareResponse, CompareResponseBuilder> {
  _$CompareResponse? _$v;

  ListBuilder<HotelSummary>? _hotels;
  ListBuilder<HotelSummary> get hotels =>
      _$this._hotels ??= ListBuilder<HotelSummary>();
  set hotels(ListBuilder<HotelSummary>? hotels) => _$this._hotels = hotels;

  ListBuilder<CompareRow>? _rows;
  ListBuilder<CompareRow> get rows =>
      _$this._rows ??= ListBuilder<CompareRow>();
  set rows(ListBuilder<CompareRow>? rows) => _$this._rows = rows;

  CompareResponseBuilder() {
    CompareResponse._defaults(this);
  }

  CompareResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotels = $v.hotels.toBuilder();
      _rows = $v.rows.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(CompareResponse other) {
    _$v = other as _$CompareResponse;
  }

  @override
  void update(void Function(CompareResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  CompareResponse build() => _build();

  _$CompareResponse _build() {
    _$CompareResponse _$result;
    try {
      _$result = _$v ??
          _$CompareResponse._(
            hotels: hotels.build(),
            rows: rows.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotels';
        hotels.build();
        _$failedField = 'rows';
        rows.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'CompareResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
