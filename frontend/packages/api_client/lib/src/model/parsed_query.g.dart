// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'parsed_query.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const ParsedQueryParsedByEnum _$parsedQueryParsedByEnum_llm =
    const ParsedQueryParsedByEnum._('llm');
const ParsedQueryParsedByEnum _$parsedQueryParsedByEnum_cassette =
    const ParsedQueryParsedByEnum._('cassette');
const ParsedQueryParsedByEnum _$parsedQueryParsedByEnum_rules =
    const ParsedQueryParsedByEnum._('rules');

ParsedQueryParsedByEnum _$parsedQueryParsedByEnumValueOf(String name) {
  switch (name) {
    case 'llm':
      return _$parsedQueryParsedByEnum_llm;
    case 'cassette':
      return _$parsedQueryParsedByEnum_cassette;
    case 'rules':
      return _$parsedQueryParsedByEnum_rules;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<ParsedQueryParsedByEnum> _$parsedQueryParsedByEnumValues =
    BuiltSet<ParsedQueryParsedByEnum>(const <ParsedQueryParsedByEnum>[
  _$parsedQueryParsedByEnum_llm,
  _$parsedQueryParsedByEnum_cassette,
  _$parsedQueryParsedByEnum_rules,
]);

Serializer<ParsedQueryParsedByEnum> _$parsedQueryParsedByEnumSerializer =
    _$ParsedQueryParsedByEnumSerializer();

class _$ParsedQueryParsedByEnumSerializer
    implements PrimitiveSerializer<ParsedQueryParsedByEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'llm': 'llm',
    'cassette': 'cassette',
    'rules': 'rules',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'llm': 'llm',
    'cassette': 'cassette',
    'rules': 'rules',
  };

  @override
  final Iterable<Type> types = const <Type>[ParsedQueryParsedByEnum];
  @override
  final String wireName = 'ParsedQueryParsedByEnum';

  @override
  Object serialize(Serializers serializers, ParsedQueryParsedByEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  ParsedQueryParsedByEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      ParsedQueryParsedByEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$ParsedQuery extends ParsedQuery {
  @override
  final BuiltList<Condition> must;
  @override
  final BuiltList<Condition> nice;
  @override
  final String? location;
  @override
  final BuiltList<String> unmapped;
  @override
  final UnitFilter? unitFilter;
  @override
  final ParsedQueryParsedByEnum? parsedBy;

  factory _$ParsedQuery([void Function(ParsedQueryBuilder)? updates]) =>
      (ParsedQueryBuilder()..update(updates))._build();

  _$ParsedQuery._(
      {required this.must,
      required this.nice,
      this.location,
      required this.unmapped,
      this.unitFilter,
      this.parsedBy})
      : super._();
  @override
  ParsedQuery rebuild(void Function(ParsedQueryBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ParsedQueryBuilder toBuilder() => ParsedQueryBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ParsedQuery &&
        must == other.must &&
        nice == other.nice &&
        location == other.location &&
        unmapped == other.unmapped &&
        unitFilter == other.unitFilter &&
        parsedBy == other.parsedBy;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, must.hashCode);
    _$hash = $jc(_$hash, nice.hashCode);
    _$hash = $jc(_$hash, location.hashCode);
    _$hash = $jc(_$hash, unmapped.hashCode);
    _$hash = $jc(_$hash, unitFilter.hashCode);
    _$hash = $jc(_$hash, parsedBy.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ParsedQuery')
          ..add('must', must)
          ..add('nice', nice)
          ..add('location', location)
          ..add('unmapped', unmapped)
          ..add('unitFilter', unitFilter)
          ..add('parsedBy', parsedBy))
        .toString();
  }
}

class ParsedQueryBuilder implements Builder<ParsedQuery, ParsedQueryBuilder> {
  _$ParsedQuery? _$v;

  ListBuilder<Condition>? _must;
  ListBuilder<Condition> get must => _$this._must ??= ListBuilder<Condition>();
  set must(ListBuilder<Condition>? must) => _$this._must = must;

  ListBuilder<Condition>? _nice;
  ListBuilder<Condition> get nice => _$this._nice ??= ListBuilder<Condition>();
  set nice(ListBuilder<Condition>? nice) => _$this._nice = nice;

  String? _location;
  String? get location => _$this._location;
  set location(String? location) => _$this._location = location;

  ListBuilder<String>? _unmapped;
  ListBuilder<String> get unmapped =>
      _$this._unmapped ??= ListBuilder<String>();
  set unmapped(ListBuilder<String>? unmapped) => _$this._unmapped = unmapped;

  UnitFilterBuilder? _unitFilter;
  UnitFilterBuilder get unitFilter =>
      _$this._unitFilter ??= UnitFilterBuilder();
  set unitFilter(UnitFilterBuilder? unitFilter) =>
      _$this._unitFilter = unitFilter;

  ParsedQueryParsedByEnum? _parsedBy;
  ParsedQueryParsedByEnum? get parsedBy => _$this._parsedBy;
  set parsedBy(ParsedQueryParsedByEnum? parsedBy) =>
      _$this._parsedBy = parsedBy;

  ParsedQueryBuilder() {
    ParsedQuery._defaults(this);
  }

  ParsedQueryBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _must = $v.must.toBuilder();
      _nice = $v.nice.toBuilder();
      _location = $v.location;
      _unmapped = $v.unmapped.toBuilder();
      _unitFilter = $v.unitFilter?.toBuilder();
      _parsedBy = $v.parsedBy;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ParsedQuery other) {
    _$v = other as _$ParsedQuery;
  }

  @override
  void update(void Function(ParsedQueryBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ParsedQuery build() => _build();

  _$ParsedQuery _build() {
    _$ParsedQuery _$result;
    try {
      _$result = _$v ??
          _$ParsedQuery._(
            must: must.build(),
            nice: nice.build(),
            location: location,
            unmapped: unmapped.build(),
            unitFilter: _unitFilter?.build(),
            parsedBy: parsedBy,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'must';
        must.build();
        _$failedField = 'nice';
        nice.build();

        _$failedField = 'unmapped';
        unmapped.build();
        _$failedField = 'unitFilter';
        _unitFilter?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'ParsedQuery', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
