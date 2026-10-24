// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_query.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnum_eq =
    const FeatureSpecQueryDefaultOpEnum._('eq');
const FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnum_neq =
    const FeatureSpecQueryDefaultOpEnum._('neq');
const FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnum_lte =
    const FeatureSpecQueryDefaultOpEnum._('lte');
const FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnum_gte =
    const FeatureSpecQueryDefaultOpEnum._('gte');
const FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnum_in_ =
    const FeatureSpecQueryDefaultOpEnum._('in_');

FeatureSpecQueryDefaultOpEnum _$featureSpecQueryDefaultOpEnumValueOf(
    String name) {
  switch (name) {
    case 'eq':
      return _$featureSpecQueryDefaultOpEnum_eq;
    case 'neq':
      return _$featureSpecQueryDefaultOpEnum_neq;
    case 'lte':
      return _$featureSpecQueryDefaultOpEnum_lte;
    case 'gte':
      return _$featureSpecQueryDefaultOpEnum_gte;
    case 'in_':
      return _$featureSpecQueryDefaultOpEnum_in_;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecQueryDefaultOpEnum>
    _$featureSpecQueryDefaultOpEnumValues = BuiltSet<
        FeatureSpecQueryDefaultOpEnum>(const <FeatureSpecQueryDefaultOpEnum>[
  _$featureSpecQueryDefaultOpEnum_eq,
  _$featureSpecQueryDefaultOpEnum_neq,
  _$featureSpecQueryDefaultOpEnum_lte,
  _$featureSpecQueryDefaultOpEnum_gte,
  _$featureSpecQueryDefaultOpEnum_in_,
]);

const FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnum_eq =
    const FeatureSpecQueryNegationOpEnum._('eq');
const FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnum_neq =
    const FeatureSpecQueryNegationOpEnum._('neq');
const FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnum_lte =
    const FeatureSpecQueryNegationOpEnum._('lte');
const FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnum_gte =
    const FeatureSpecQueryNegationOpEnum._('gte');
const FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnum_in_ =
    const FeatureSpecQueryNegationOpEnum._('in_');

FeatureSpecQueryNegationOpEnum _$featureSpecQueryNegationOpEnumValueOf(
    String name) {
  switch (name) {
    case 'eq':
      return _$featureSpecQueryNegationOpEnum_eq;
    case 'neq':
      return _$featureSpecQueryNegationOpEnum_neq;
    case 'lte':
      return _$featureSpecQueryNegationOpEnum_lte;
    case 'gte':
      return _$featureSpecQueryNegationOpEnum_gte;
    case 'in_':
      return _$featureSpecQueryNegationOpEnum_in_;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureSpecQueryNegationOpEnum>
    _$featureSpecQueryNegationOpEnumValues = BuiltSet<
        FeatureSpecQueryNegationOpEnum>(const <FeatureSpecQueryNegationOpEnum>[
  _$featureSpecQueryNegationOpEnum_eq,
  _$featureSpecQueryNegationOpEnum_neq,
  _$featureSpecQueryNegationOpEnum_lte,
  _$featureSpecQueryNegationOpEnum_gte,
  _$featureSpecQueryNegationOpEnum_in_,
]);

Serializer<FeatureSpecQueryDefaultOpEnum>
    _$featureSpecQueryDefaultOpEnumSerializer =
    _$FeatureSpecQueryDefaultOpEnumSerializer();
Serializer<FeatureSpecQueryNegationOpEnum>
    _$featureSpecQueryNegationOpEnumSerializer =
    _$FeatureSpecQueryNegationOpEnumSerializer();

class _$FeatureSpecQueryDefaultOpEnumSerializer
    implements PrimitiveSerializer<FeatureSpecQueryDefaultOpEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'eq': 'eq',
    'neq': 'neq',
    'lte': 'lte',
    'gte': 'gte',
    'in_': 'in',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'eq': 'eq',
    'neq': 'neq',
    'lte': 'lte',
    'gte': 'gte',
    'in': 'in_',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecQueryDefaultOpEnum];
  @override
  final String wireName = 'FeatureSpecQueryDefaultOpEnum';

  @override
  Object serialize(
          Serializers serializers, FeatureSpecQueryDefaultOpEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecQueryDefaultOpEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecQueryDefaultOpEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecQueryNegationOpEnumSerializer
    implements PrimitiveSerializer<FeatureSpecQueryNegationOpEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'eq': 'eq',
    'neq': 'neq',
    'lte': 'lte',
    'gte': 'gte',
    'in_': 'in',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'eq': 'eq',
    'neq': 'neq',
    'lte': 'lte',
    'gte': 'gte',
    'in': 'in_',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureSpecQueryNegationOpEnum];
  @override
  final String wireName = 'FeatureSpecQueryNegationOpEnum';

  @override
  Object serialize(
          Serializers serializers, FeatureSpecQueryNegationOpEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureSpecQueryNegationOpEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureSpecQueryNegationOpEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureSpecQuery extends FeatureSpecQuery {
  @override
  final BuiltList<String>? synonymsRu;
  @override
  final FeatureSpecQueryDefaultOpEnum? defaultOp;
  @override
  final FeatureSpecQueryDefaultValue? defaultValue;
  @override
  final FeatureSpecQueryNegationOpEnum? negationOp;

  factory _$FeatureSpecQuery(
          [void Function(FeatureSpecQueryBuilder)? updates]) =>
      (FeatureSpecQueryBuilder()..update(updates))._build();

  _$FeatureSpecQuery._(
      {this.synonymsRu, this.defaultOp, this.defaultValue, this.negationOp})
      : super._();
  @override
  FeatureSpecQuery rebuild(void Function(FeatureSpecQueryBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecQueryBuilder toBuilder() =>
      FeatureSpecQueryBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecQuery &&
        synonymsRu == other.synonymsRu &&
        defaultOp == other.defaultOp &&
        defaultValue == other.defaultValue &&
        negationOp == other.negationOp;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, synonymsRu.hashCode);
    _$hash = $jc(_$hash, defaultOp.hashCode);
    _$hash = $jc(_$hash, defaultValue.hashCode);
    _$hash = $jc(_$hash, negationOp.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecQuery')
          ..add('synonymsRu', synonymsRu)
          ..add('defaultOp', defaultOp)
          ..add('defaultValue', defaultValue)
          ..add('negationOp', negationOp))
        .toString();
  }
}

class FeatureSpecQueryBuilder
    implements Builder<FeatureSpecQuery, FeatureSpecQueryBuilder> {
  _$FeatureSpecQuery? _$v;

  ListBuilder<String>? _synonymsRu;
  ListBuilder<String> get synonymsRu =>
      _$this._synonymsRu ??= ListBuilder<String>();
  set synonymsRu(ListBuilder<String>? synonymsRu) =>
      _$this._synonymsRu = synonymsRu;

  FeatureSpecQueryDefaultOpEnum? _defaultOp;
  FeatureSpecQueryDefaultOpEnum? get defaultOp => _$this._defaultOp;
  set defaultOp(FeatureSpecQueryDefaultOpEnum? defaultOp) =>
      _$this._defaultOp = defaultOp;

  FeatureSpecQueryDefaultValueBuilder? _defaultValue;
  FeatureSpecQueryDefaultValueBuilder get defaultValue =>
      _$this._defaultValue ??= FeatureSpecQueryDefaultValueBuilder();
  set defaultValue(FeatureSpecQueryDefaultValueBuilder? defaultValue) =>
      _$this._defaultValue = defaultValue;

  FeatureSpecQueryNegationOpEnum? _negationOp;
  FeatureSpecQueryNegationOpEnum? get negationOp => _$this._negationOp;
  set negationOp(FeatureSpecQueryNegationOpEnum? negationOp) =>
      _$this._negationOp = negationOp;

  FeatureSpecQueryBuilder() {
    FeatureSpecQuery._defaults(this);
  }

  FeatureSpecQueryBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _synonymsRu = $v.synonymsRu?.toBuilder();
      _defaultOp = $v.defaultOp;
      _defaultValue = $v.defaultValue?.toBuilder();
      _negationOp = $v.negationOp;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecQuery other) {
    _$v = other as _$FeatureSpecQuery;
  }

  @override
  void update(void Function(FeatureSpecQueryBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecQuery build() => _build();

  _$FeatureSpecQuery _build() {
    _$FeatureSpecQuery _$result;
    try {
      _$result = _$v ??
          _$FeatureSpecQuery._(
            synonymsRu: _synonymsRu?.build(),
            defaultOp: defaultOp,
            defaultValue: _defaultValue?.build(),
            negationOp: negationOp,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'synonymsRu';
        _synonymsRu?.build();

        _$failedField = 'defaultValue';
        _defaultValue?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpecQuery', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
