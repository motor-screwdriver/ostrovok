// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'search_result_rooms.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SearchResultRooms extends SearchResultRooms {
  @override
  final String rooms;
  @override
  final int count;
  @override
  final int total;

  factory _$SearchResultRooms(
          [void Function(SearchResultRoomsBuilder)? updates]) =>
      (SearchResultRoomsBuilder()..update(updates))._build();

  _$SearchResultRooms._(
      {required this.rooms, required this.count, required this.total})
      : super._();
  @override
  SearchResultRooms rebuild(void Function(SearchResultRoomsBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SearchResultRoomsBuilder toBuilder() =>
      SearchResultRoomsBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SearchResultRooms &&
        rooms == other.rooms &&
        count == other.count &&
        total == other.total;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, rooms.hashCode);
    _$hash = $jc(_$hash, count.hashCode);
    _$hash = $jc(_$hash, total.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SearchResultRooms')
          ..add('rooms', rooms)
          ..add('count', count)
          ..add('total', total))
        .toString();
  }
}

class SearchResultRoomsBuilder
    implements Builder<SearchResultRooms, SearchResultRoomsBuilder> {
  _$SearchResultRooms? _$v;

  String? _rooms;
  String? get rooms => _$this._rooms;
  set rooms(String? rooms) => _$this._rooms = rooms;

  int? _count;
  int? get count => _$this._count;
  set count(int? count) => _$this._count = count;

  int? _total;
  int? get total => _$this._total;
  set total(int? total) => _$this._total = total;

  SearchResultRoomsBuilder() {
    SearchResultRooms._defaults(this);
  }

  SearchResultRoomsBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _rooms = $v.rooms;
      _count = $v.count;
      _total = $v.total;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SearchResultRooms other) {
    _$v = other as _$SearchResultRooms;
  }

  @override
  void update(void Function(SearchResultRoomsBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SearchResultRooms build() => _build();

  _$SearchResultRooms _build() {
    final _$result = _$v ??
        _$SearchResultRooms._(
          rooms: BuiltValueNullFieldError.checkNotNull(
              rooms, r'SearchResultRooms', 'rooms'),
          count: BuiltValueNullFieldError.checkNotNull(
              count, r'SearchResultRooms', 'count'),
          total: BuiltValueNullFieldError.checkNotNull(
              total, r'SearchResultRooms', 'total'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
