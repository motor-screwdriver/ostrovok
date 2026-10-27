// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'room_request_wishes_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$RoomRequestWishesInner extends RoomRequestWishesInner {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final int? fromFloor;

  factory _$RoomRequestWishesInner(
          [void Function(RoomRequestWishesInnerBuilder)? updates]) =>
      (RoomRequestWishesInnerBuilder()..update(updates))._build();

  _$RoomRequestWishesInner._(
      {required this.featureCode, required this.title, this.fromFloor})
      : super._();
  @override
  RoomRequestWishesInner rebuild(
          void Function(RoomRequestWishesInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomRequestWishesInnerBuilder toBuilder() =>
      RoomRequestWishesInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomRequestWishesInner &&
        featureCode == other.featureCode &&
        title == other.title &&
        fromFloor == other.fromFloor;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, fromFloor.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomRequestWishesInner')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('fromFloor', fromFloor))
        .toString();
  }
}

class RoomRequestWishesInnerBuilder
    implements Builder<RoomRequestWishesInner, RoomRequestWishesInnerBuilder> {
  _$RoomRequestWishesInner? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  int? _fromFloor;
  int? get fromFloor => _$this._fromFloor;
  set fromFloor(int? fromFloor) => _$this._fromFloor = fromFloor;

  RoomRequestWishesInnerBuilder() {
    RoomRequestWishesInner._defaults(this);
  }

  RoomRequestWishesInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _fromFloor = $v.fromFloor;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomRequestWishesInner other) {
    _$v = other as _$RoomRequestWishesInner;
  }

  @override
  void update(void Function(RoomRequestWishesInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomRequestWishesInner build() => _build();

  _$RoomRequestWishesInner _build() {
    final _$result = _$v ??
        _$RoomRequestWishesInner._(
          featureCode: BuiltValueNullFieldError.checkNotNull(
              featureCode, r'RoomRequestWishesInner', 'featureCode'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'RoomRequestWishesInner', 'title'),
          fromFloor: fromFloor,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
