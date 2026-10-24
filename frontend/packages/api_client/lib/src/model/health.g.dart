// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'health.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const HealthStatusEnum _$healthStatusEnum_ok = const HealthStatusEnum._('ok');
const HealthStatusEnum _$healthStatusEnum_degraded =
    const HealthStatusEnum._('degraded');
const HealthStatusEnum _$healthStatusEnum_down =
    const HealthStatusEnum._('down');

HealthStatusEnum _$healthStatusEnumValueOf(String name) {
  switch (name) {
    case 'ok':
      return _$healthStatusEnum_ok;
    case 'degraded':
      return _$healthStatusEnum_degraded;
    case 'down':
      return _$healthStatusEnum_down;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HealthStatusEnum> _$healthStatusEnumValues =
    BuiltSet<HealthStatusEnum>(const <HealthStatusEnum>[
  _$healthStatusEnum_ok,
  _$healthStatusEnum_degraded,
  _$healthStatusEnum_down,
]);

const HealthDepsEnum _$healthDepsEnum_ok = const HealthDepsEnum._('ok');
const HealthDepsEnum _$healthDepsEnum_down = const HealthDepsEnum._('down');
const HealthDepsEnum _$healthDepsEnum_disabled =
    const HealthDepsEnum._('disabled');

HealthDepsEnum _$healthDepsEnumValueOf(String name) {
  switch (name) {
    case 'ok':
      return _$healthDepsEnum_ok;
    case 'down':
      return _$healthDepsEnum_down;
    case 'disabled':
      return _$healthDepsEnum_disabled;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HealthDepsEnum> _$healthDepsEnumValues =
    BuiltSet<HealthDepsEnum>(const <HealthDepsEnum>[
  _$healthDepsEnum_ok,
  _$healthDepsEnum_down,
  _$healthDepsEnum_disabled,
]);

Serializer<HealthStatusEnum> _$healthStatusEnumSerializer =
    _$HealthStatusEnumSerializer();
Serializer<HealthDepsEnum> _$healthDepsEnumSerializer =
    _$HealthDepsEnumSerializer();

class _$HealthStatusEnumSerializer
    implements PrimitiveSerializer<HealthStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'ok': 'ok',
    'degraded': 'degraded',
    'down': 'down',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'ok': 'ok',
    'degraded': 'degraded',
    'down': 'down',
  };

  @override
  final Iterable<Type> types = const <Type>[HealthStatusEnum];
  @override
  final String wireName = 'HealthStatusEnum';

  @override
  Object serialize(Serializers serializers, HealthStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HealthStatusEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HealthStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$HealthDepsEnumSerializer
    implements PrimitiveSerializer<HealthDepsEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'ok': 'ok',
    'down': 'down',
    'disabled': 'disabled',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'ok': 'ok',
    'down': 'down',
    'disabled': 'disabled',
  };

  @override
  final Iterable<Type> types = const <Type>[HealthDepsEnum];
  @override
  final String wireName = 'HealthDepsEnum';

  @override
  Object serialize(Serializers serializers, HealthDepsEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HealthDepsEnum deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HealthDepsEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Health extends Health {
  @override
  final HealthStatusEnum status;
  @override
  final BuiltMap<String, HealthDepsEnum> deps;

  factory _$Health([void Function(HealthBuilder)? updates]) =>
      (HealthBuilder()..update(updates))._build();

  _$Health._({required this.status, required this.deps}) : super._();
  @override
  Health rebuild(void Function(HealthBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HealthBuilder toBuilder() => HealthBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Health && status == other.status && deps == other.deps;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, deps.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Health')
          ..add('status', status)
          ..add('deps', deps))
        .toString();
  }
}

class HealthBuilder implements Builder<Health, HealthBuilder> {
  _$Health? _$v;

  HealthStatusEnum? _status;
  HealthStatusEnum? get status => _$this._status;
  set status(HealthStatusEnum? status) => _$this._status = status;

  MapBuilder<String, HealthDepsEnum>? _deps;
  MapBuilder<String, HealthDepsEnum> get deps =>
      _$this._deps ??= MapBuilder<String, HealthDepsEnum>();
  set deps(MapBuilder<String, HealthDepsEnum>? deps) => _$this._deps = deps;

  HealthBuilder() {
    Health._defaults(this);
  }

  HealthBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _status = $v.status;
      _deps = $v.deps.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Health other) {
    _$v = other as _$Health;
  }

  @override
  void update(void Function(HealthBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Health build() => _build();

  _$Health _build() {
    _$Health _$result;
    try {
      _$result = _$v ??
          _$Health._(
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'Health', 'status'),
            deps: deps.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'deps';
        deps.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'Health', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
