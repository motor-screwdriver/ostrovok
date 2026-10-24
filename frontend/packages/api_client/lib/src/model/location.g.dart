// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'location.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const LocationKindEnum _$locationKindEnum_district =
    const LocationKindEnum._('district');
const LocationKindEnum _$locationKindEnum_neighbourhood =
    const LocationKindEnum._('neighbourhood');

LocationKindEnum _$locationKindEnumValueOf(String name) {
  switch (name) {
    case 'district':
      return _$locationKindEnum_district;
    case 'neighbourhood':
      return _$locationKindEnum_neighbourhood;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<LocationKindEnum> _$locationKindEnumValues =
    BuiltSet<LocationKindEnum>(const <LocationKindEnum>[
  _$locationKindEnum_district,
  _$locationKindEnum_neighbourhood,
]);

Serializer<LocationKindEnum> _$locationKindEnumSerializer =
    _$LocationKindEnumSerializer();

class _$LocationKindEnumSerializer
    implements PrimitiveSerializer<LocationKindEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'district': 'district',
    'neighbourhood': 'neighbourhood',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'district': 'district',
    'neighbourhood': 'neighbourhood',
  };

  @override
  final Iterable<Type> types = const <Type>[LocationKindEnum];
  @override
  final String wireName = 'LocationKindEnum';

  @override
  Object serialize(Serializers serializers, LocationKindEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  LocationKindEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      LocationKindEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Location extends Location {
  @override
  final String code;
  @override
  final String name;
  @override
  final LocationKindEnum kind;
  @override
  final String? parentCode;

  factory _$Location([void Function(LocationBuilder)? updates]) =>
      (LocationBuilder()..update(updates))._build();

  _$Location._(
      {required this.code,
      required this.name,
      required this.kind,
      this.parentCode})
      : super._();
  @override
  Location rebuild(void Function(LocationBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  LocationBuilder toBuilder() => LocationBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Location &&
        code == other.code &&
        name == other.name &&
        kind == other.kind &&
        parentCode == other.parentCode;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, code.hashCode);
    _$hash = $jc(_$hash, name.hashCode);
    _$hash = $jc(_$hash, kind.hashCode);
    _$hash = $jc(_$hash, parentCode.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Location')
          ..add('code', code)
          ..add('name', name)
          ..add('kind', kind)
          ..add('parentCode', parentCode))
        .toString();
  }
}

class LocationBuilder implements Builder<Location, LocationBuilder> {
  _$Location? _$v;

  String? _code;
  String? get code => _$this._code;
  set code(String? code) => _$this._code = code;

  String? _name;
  String? get name => _$this._name;
  set name(String? name) => _$this._name = name;

  LocationKindEnum? _kind;
  LocationKindEnum? get kind => _$this._kind;
  set kind(LocationKindEnum? kind) => _$this._kind = kind;

  String? _parentCode;
  String? get parentCode => _$this._parentCode;
  set parentCode(String? parentCode) => _$this._parentCode = parentCode;

  LocationBuilder() {
    Location._defaults(this);
  }

  LocationBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _code = $v.code;
      _name = $v.name;
      _kind = $v.kind;
      _parentCode = $v.parentCode;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Location other) {
    _$v = other as _$Location;
  }

  @override
  void update(void Function(LocationBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Location build() => _build();

  _$Location _build() {
    final _$result = _$v ??
        _$Location._(
          code:
              BuiltValueNullFieldError.checkNotNull(code, r'Location', 'code'),
          name:
              BuiltValueNullFieldError.checkNotNull(name, r'Location', 'name'),
          kind:
              BuiltValueNullFieldError.checkNotNull(kind, r'Location', 'kind'),
          parentCode: parentCode,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
