// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'condition.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const ConditionOpEnum _$conditionOpEnum_eq = const ConditionOpEnum._('eq');
const ConditionOpEnum _$conditionOpEnum_neq = const ConditionOpEnum._('neq');
const ConditionOpEnum _$conditionOpEnum_lte = const ConditionOpEnum._('lte');
const ConditionOpEnum _$conditionOpEnum_gte = const ConditionOpEnum._('gte');
const ConditionOpEnum _$conditionOpEnum_in_ = const ConditionOpEnum._('in_');

ConditionOpEnum _$conditionOpEnumValueOf(String name) {
  switch (name) {
    case 'eq':
      return _$conditionOpEnum_eq;
    case 'neq':
      return _$conditionOpEnum_neq;
    case 'lte':
      return _$conditionOpEnum_lte;
    case 'gte':
      return _$conditionOpEnum_gte;
    case 'in_':
      return _$conditionOpEnum_in_;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<ConditionOpEnum> _$conditionOpEnumValues =
    BuiltSet<ConditionOpEnum>(const <ConditionOpEnum>[
  _$conditionOpEnum_eq,
  _$conditionOpEnum_neq,
  _$conditionOpEnum_lte,
  _$conditionOpEnum_gte,
  _$conditionOpEnum_in_,
]);

Serializer<ConditionOpEnum> _$conditionOpEnumSerializer =
    _$ConditionOpEnumSerializer();

class _$ConditionOpEnumSerializer
    implements PrimitiveSerializer<ConditionOpEnum> {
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
  final Iterable<Type> types = const <Type>[ConditionOpEnum];
  @override
  final String wireName = 'ConditionOpEnum';

  @override
  Object serialize(Serializers serializers, ConditionOpEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  ConditionOpEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      ConditionOpEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Condition extends Condition {
  @override
  final String featureCode;
  @override
  final ConditionOpEnum op;
  @override
  final JsonObject? value;
  @override
  final String? detail;
  @override
  final BuiltList<String>? values;
  @override
  final String? sourceText;
  @override
  final bool? hard;
  @override
  final String? group;

  factory _$Condition([void Function(ConditionBuilder)? updates]) =>
      (ConditionBuilder()..update(updates))._build();

  _$Condition._(
      {required this.featureCode,
      required this.op,
      this.value,
      this.detail,
      this.values,
      this.sourceText,
      this.hard,
      this.group})
      : super._();
  @override
  Condition rebuild(void Function(ConditionBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ConditionBuilder toBuilder() => ConditionBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Condition &&
        featureCode == other.featureCode &&
        op == other.op &&
        value == other.value &&
        detail == other.detail &&
        values == other.values &&
        sourceText == other.sourceText &&
        hard == other.hard &&
        group == other.group;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, op.hashCode);
    _$hash = $jc(_$hash, value.hashCode);
    _$hash = $jc(_$hash, detail.hashCode);
    _$hash = $jc(_$hash, values.hashCode);
    _$hash = $jc(_$hash, sourceText.hashCode);
    _$hash = $jc(_$hash, hard.hashCode);
    _$hash = $jc(_$hash, group.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Condition')
          ..add('featureCode', featureCode)
          ..add('op', op)
          ..add('value', value)
          ..add('detail', detail)
          ..add('values', values)
          ..add('sourceText', sourceText)
          ..add('hard', hard)
          ..add('group', group))
        .toString();
  }
}

class ConditionBuilder implements Builder<Condition, ConditionBuilder> {
  _$Condition? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  ConditionOpEnum? _op;
  ConditionOpEnum? get op => _$this._op;
  set op(ConditionOpEnum? op) => _$this._op = op;

  JsonObject? _value;
  JsonObject? get value => _$this._value;
  set value(JsonObject? value) => _$this._value = value;

  String? _detail;
  String? get detail => _$this._detail;
  set detail(String? detail) => _$this._detail = detail;

  ListBuilder<String>? _values;
  ListBuilder<String> get values => _$this._values ??= ListBuilder<String>();
  set values(ListBuilder<String>? values) => _$this._values = values;

  String? _sourceText;
  String? get sourceText => _$this._sourceText;
  set sourceText(String? sourceText) => _$this._sourceText = sourceText;

  bool? _hard;
  bool? get hard => _$this._hard;
  set hard(bool? hard) => _$this._hard = hard;

  String? _group;
  String? get group => _$this._group;
  set group(String? group) => _$this._group = group;

  ConditionBuilder() {
    Condition._defaults(this);
  }

  ConditionBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _op = $v.op;
      _value = $v.value;
      _detail = $v.detail;
      _values = $v.values?.toBuilder();
      _sourceText = $v.sourceText;
      _hard = $v.hard;
      _group = $v.group;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Condition other) {
    _$v = other as _$Condition;
  }

  @override
  void update(void Function(ConditionBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Condition build() => _build();

  _$Condition _build() {
    _$Condition _$result;
    try {
      _$result = _$v ??
          _$Condition._(
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'Condition', 'featureCode'),
            op: BuiltValueNullFieldError.checkNotNull(op, r'Condition', 'op'),
            value: value,
            detail: detail,
            values: _values?.build(),
            sourceText: sourceText,
            hard: hard,
            group: group,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'values';
        _values?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'Condition', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
