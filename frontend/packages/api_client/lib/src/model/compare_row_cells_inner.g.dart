// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'compare_row_cells_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const CompareRowCellsInnerStatusEnum _$compareRowCellsInnerStatusEnum_known =
    const CompareRowCellsInnerStatusEnum._('known');
const CompareRowCellsInnerStatusEnum _$compareRowCellsInnerStatusEnum_unknown =
    const CompareRowCellsInnerStatusEnum._('unknown');
const CompareRowCellsInnerStatusEnum _$compareRowCellsInnerStatusEnum_conflict =
    const CompareRowCellsInnerStatusEnum._('conflict');
const CompareRowCellsInnerStatusEnum _$compareRowCellsInnerStatusEnum_stale =
    const CompareRowCellsInnerStatusEnum._('stale');

CompareRowCellsInnerStatusEnum _$compareRowCellsInnerStatusEnumValueOf(
    String name) {
  switch (name) {
    case 'known':
      return _$compareRowCellsInnerStatusEnum_known;
    case 'unknown':
      return _$compareRowCellsInnerStatusEnum_unknown;
    case 'conflict':
      return _$compareRowCellsInnerStatusEnum_conflict;
    case 'stale':
      return _$compareRowCellsInnerStatusEnum_stale;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<CompareRowCellsInnerStatusEnum>
    _$compareRowCellsInnerStatusEnumValues = BuiltSet<
        CompareRowCellsInnerStatusEnum>(const <CompareRowCellsInnerStatusEnum>[
  _$compareRowCellsInnerStatusEnum_known,
  _$compareRowCellsInnerStatusEnum_unknown,
  _$compareRowCellsInnerStatusEnum_conflict,
  _$compareRowCellsInnerStatusEnum_stale,
]);

Serializer<CompareRowCellsInnerStatusEnum>
    _$compareRowCellsInnerStatusEnumSerializer =
    _$CompareRowCellsInnerStatusEnumSerializer();

class _$CompareRowCellsInnerStatusEnumSerializer
    implements PrimitiveSerializer<CompareRowCellsInnerStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'known': 'known',
    'unknown': 'unknown',
    'conflict': 'conflict',
    'stale': 'stale',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'known': 'known',
    'unknown': 'unknown',
    'conflict': 'conflict',
    'stale': 'stale',
  };

  @override
  final Iterable<Type> types = const <Type>[CompareRowCellsInnerStatusEnum];
  @override
  final String wireName = 'CompareRowCellsInnerStatusEnum';

  @override
  Object serialize(
          Serializers serializers, CompareRowCellsInnerStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  CompareRowCellsInnerStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      CompareRowCellsInnerStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$CompareRowCellsInner extends CompareRowCellsInner {
  @override
  final String hotelId;
  @override
  final JsonObject? value;
  @override
  final BuiltMap<String, JsonObject?>? details;
  @override
  final CompareRowCellsInnerStatusEnum status;
  @override
  final num confidence;
  @override
  final String? unitLabel;
  @override
  final int? unitsTotal;
  @override
  final int? unitsPositive;
  @override
  final int? roomsTotal;
  @override
  final String? roomsPositive;

  factory _$CompareRowCellsInner(
          [void Function(CompareRowCellsInnerBuilder)? updates]) =>
      (CompareRowCellsInnerBuilder()..update(updates))._build();

  _$CompareRowCellsInner._(
      {required this.hotelId,
      this.value,
      this.details,
      required this.status,
      required this.confidence,
      this.unitLabel,
      this.unitsTotal,
      this.unitsPositive,
      this.roomsTotal,
      this.roomsPositive})
      : super._();
  @override
  CompareRowCellsInner rebuild(
          void Function(CompareRowCellsInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  CompareRowCellsInnerBuilder toBuilder() =>
      CompareRowCellsInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is CompareRowCellsInner &&
        hotelId == other.hotelId &&
        value == other.value &&
        details == other.details &&
        status == other.status &&
        confidence == other.confidence &&
        unitLabel == other.unitLabel &&
        unitsTotal == other.unitsTotal &&
        unitsPositive == other.unitsPositive &&
        roomsTotal == other.roomsTotal &&
        roomsPositive == other.roomsPositive;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotelId.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, details.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, confidence.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jc(_$hash, unitsTotal.hashCode);
    _$hash = $jc(_$hash, unitsPositive.hashCode);
    _$hash = $jc(_$hash, roomsTotal.hashCode);
    _$hash = $jc(_$hash, roomsPositive.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'CompareRowCellsInner')
          ..add('hotelId', hotelId)
          ..add('value', value)
          ..add('details', details)
          ..add('status', status)
          ..add('confidence', confidence)
          ..add('unitLabel', unitLabel)
          ..add('unitsTotal', unitsTotal)
          ..add('unitsPositive', unitsPositive)
          ..add('roomsTotal', roomsTotal)
          ..add('roomsPositive', roomsPositive))
        .toString();
  }
}

class CompareRowCellsInnerBuilder
    implements Builder<CompareRowCellsInner, CompareRowCellsInnerBuilder> {
  _$CompareRowCellsInner? _$v;

  String? _hotelId;
  String? get hotelId => _$this._hotelId;
  set hotelId(String? hotelId) => _$this._hotelId = hotelId;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  MapBuilder<String, JsonObject?>? _details;
  MapBuilder<String, JsonObject?> get details =>
      _$this._details ??= MapBuilder<String, JsonObject?>();
  set details(MapBuilder<String, JsonObject?>? details) =>
      _$this._details = details;

  CompareRowCellsInnerStatusEnum? _status;
  CompareRowCellsInnerStatusEnum? get status => _$this._status;
  set status(CompareRowCellsInnerStatusEnum? status) => _$this._status = status;

  num? _confidence;
  num? get confidence => _$this._confidence;
  set confidence(num? confidence) => _$this._confidence = confidence;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(String? unitLabel) => _$this._unitLabel = unitLabel;

  int? _unitsTotal;
  int? get unitsTotal => _$this._unitsTotal;
  set unitsTotal(int? unitsTotal) => _$this._unitsTotal = unitsTotal;

  int? _unitsPositive;
  int? get unitsPositive => _$this._unitsPositive;
  set unitsPositive(int? unitsPositive) =>
      _$this._unitsPositive = unitsPositive;

  int? _roomsTotal;
  int? get roomsTotal => _$this._roomsTotal;
  set roomsTotal(int? roomsTotal) => _$this._roomsTotal = roomsTotal;

  String? _roomsPositive;
  String? get roomsPositive => _$this._roomsPositive;
  set roomsPositive(String? roomsPositive) =>
      _$this._roomsPositive = roomsPositive;

  CompareRowCellsInnerBuilder() {
    CompareRowCellsInner._defaults(this);
  }

  CompareRowCellsInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotelId = $v.hotelId;
      _value = $v.value;
      _details = $v.details?.toBuilder();
      _status = $v.status;
      _confidence = $v.confidence;
      _unitLabel = $v.unitLabel;
      _unitsTotal = $v.unitsTotal;
      _unitsPositive = $v.unitsPositive;
      _roomsTotal = $v.roomsTotal;
      _roomsPositive = $v.roomsPositive;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(CompareRowCellsInner other) {
    _$v = other as _$CompareRowCellsInner;
  }

  @override
  void update(void Function(CompareRowCellsInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  CompareRowCellsInner build() => _build();

  _$CompareRowCellsInner _build() {
    _$CompareRowCellsInner _$result;
    try {
      _$result = _$v ??
          _$CompareRowCellsInner._(
            hotelId: BuiltValueNullFieldError.checkNotNull(
                hotelId, r'CompareRowCellsInner', 'hotelId'),
            value: value,
            details: _details?.build(),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'CompareRowCellsInner', 'status'),
            confidence: BuiltValueNullFieldError.checkNotNull(
                confidence, r'CompareRowCellsInner', 'confidence'),
            unitLabel: unitLabel,
            unitsTotal: unitsTotal,
            unitsPositive: unitsPositive,
            roomsTotal: roomsTotal,
            roomsPositive: roomsPositive,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'details';
        _details?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'CompareRowCellsInner', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
