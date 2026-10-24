// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'system_status_components_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const SystemStatusComponentsInnerKindEnum
    _$systemStatusComponentsInnerKindEnum_mcp =
    const SystemStatusComponentsInnerKindEnum._('mcp');
const SystemStatusComponentsInnerKindEnum
    _$systemStatusComponentsInnerKindEnum_source_ =
    const SystemStatusComponentsInnerKindEnum._('source_');
const SystemStatusComponentsInnerKindEnum
    _$systemStatusComponentsInnerKindEnum_dependency =
    const SystemStatusComponentsInnerKindEnum._('dependency');

SystemStatusComponentsInnerKindEnum
    _$systemStatusComponentsInnerKindEnumValueOf(String name) {
  switch (name) {
    case 'mcp':
      return _$systemStatusComponentsInnerKindEnum_mcp;
    case 'source_':
      return _$systemStatusComponentsInnerKindEnum_source_;
    case 'dependency':
      return _$systemStatusComponentsInnerKindEnum_dependency;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<SystemStatusComponentsInnerKindEnum>
    _$systemStatusComponentsInnerKindEnumValues = BuiltSet<
        SystemStatusComponentsInnerKindEnum>(const <SystemStatusComponentsInnerKindEnum>[
  _$systemStatusComponentsInnerKindEnum_mcp,
  _$systemStatusComponentsInnerKindEnum_source_,
  _$systemStatusComponentsInnerKindEnum_dependency,
]);

const SystemStatusComponentsInnerStatusEnum
    _$systemStatusComponentsInnerStatusEnum_ok =
    const SystemStatusComponentsInnerStatusEnum._('ok');
const SystemStatusComponentsInnerStatusEnum
    _$systemStatusComponentsInnerStatusEnum_degraded =
    const SystemStatusComponentsInnerStatusEnum._('degraded');
const SystemStatusComponentsInnerStatusEnum
    _$systemStatusComponentsInnerStatusEnum_down =
    const SystemStatusComponentsInnerStatusEnum._('down');

SystemStatusComponentsInnerStatusEnum
    _$systemStatusComponentsInnerStatusEnumValueOf(String name) {
  switch (name) {
    case 'ok':
      return _$systemStatusComponentsInnerStatusEnum_ok;
    case 'degraded':
      return _$systemStatusComponentsInnerStatusEnum_degraded;
    case 'down':
      return _$systemStatusComponentsInnerStatusEnum_down;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<SystemStatusComponentsInnerStatusEnum>
    _$systemStatusComponentsInnerStatusEnumValues = BuiltSet<
        SystemStatusComponentsInnerStatusEnum>(const <SystemStatusComponentsInnerStatusEnum>[
  _$systemStatusComponentsInnerStatusEnum_ok,
  _$systemStatusComponentsInnerStatusEnum_degraded,
  _$systemStatusComponentsInnerStatusEnum_down,
]);

Serializer<SystemStatusComponentsInnerKindEnum>
    _$systemStatusComponentsInnerKindEnumSerializer =
    _$SystemStatusComponentsInnerKindEnumSerializer();
Serializer<SystemStatusComponentsInnerStatusEnum>
    _$systemStatusComponentsInnerStatusEnumSerializer =
    _$SystemStatusComponentsInnerStatusEnumSerializer();

class _$SystemStatusComponentsInnerKindEnumSerializer
    implements PrimitiveSerializer<SystemStatusComponentsInnerKindEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'mcp': 'mcp',
    'source_': 'source',
    'dependency': 'dependency',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'mcp': 'mcp',
    'source': 'source_',
    'dependency': 'dependency',
  };

  @override
  final Iterable<Type> types = const <Type>[
    SystemStatusComponentsInnerKindEnum
  ];
  @override
  final String wireName = 'SystemStatusComponentsInnerKindEnum';

  @override
  Object serialize(
          Serializers serializers, SystemStatusComponentsInnerKindEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  SystemStatusComponentsInnerKindEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      SystemStatusComponentsInnerKindEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$SystemStatusComponentsInnerStatusEnumSerializer
    implements PrimitiveSerializer<SystemStatusComponentsInnerStatusEnum> {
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
  final Iterable<Type> types = const <Type>[
    SystemStatusComponentsInnerStatusEnum
  ];
  @override
  final String wireName = 'SystemStatusComponentsInnerStatusEnum';

  @override
  Object serialize(
          Serializers serializers, SystemStatusComponentsInnerStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  SystemStatusComponentsInnerStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      SystemStatusComponentsInnerStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$SystemStatusComponentsInner extends SystemStatusComponentsInner {
  @override
  final String name;
  @override
  final SystemStatusComponentsInnerKindEnum kind;
  @override
  final SystemStatusComponentsInnerStatusEnum status;
  @override
  final String? message;

  factory _$SystemStatusComponentsInner(
          [void Function(SystemStatusComponentsInnerBuilder)? updates]) =>
      (SystemStatusComponentsInnerBuilder()..update(updates))._build();

  _$SystemStatusComponentsInner._(
      {required this.name,
      required this.kind,
      required this.status,
      this.message})
      : super._();
  @override
  SystemStatusComponentsInner rebuild(
          void Function(SystemStatusComponentsInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SystemStatusComponentsInnerBuilder toBuilder() =>
      SystemStatusComponentsInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SystemStatusComponentsInner &&
        name == other.name &&
        kind == other.kind &&
        status == other.status &&
        message == other.message;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, name.hashCode);
    _$hash = $jc(_$hash, kind.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, message.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SystemStatusComponentsInner')
          ..add('name', name)
          ..add('kind', kind)
          ..add('status', status)
          ..add('message', message))
        .toString();
  }
}

class SystemStatusComponentsInnerBuilder
    implements
        Builder<SystemStatusComponentsInner,
            SystemStatusComponentsInnerBuilder> {
  _$SystemStatusComponentsInner? _$v;

  String? _name;
  String? get name => _$this._name;
  set name(String? name) => _$this._name = name;

  SystemStatusComponentsInnerKindEnum? _kind;
  SystemStatusComponentsInnerKindEnum? get kind => _$this._kind;
  set kind(SystemStatusComponentsInnerKindEnum? kind) => _$this._kind = kind;

  SystemStatusComponentsInnerStatusEnum? _status;
  SystemStatusComponentsInnerStatusEnum? get status => _$this._status;
  set status(SystemStatusComponentsInnerStatusEnum? status) =>
      _$this._status = status;

  String? _message;
  String? get message => _$this._message;
  set message(String? message) => _$this._message = message;

  SystemStatusComponentsInnerBuilder() {
    SystemStatusComponentsInner._defaults(this);
  }

  SystemStatusComponentsInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _name = $v.name;
      _kind = $v.kind;
      _status = $v.status;
      _message = $v.message;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SystemStatusComponentsInner other) {
    _$v = other as _$SystemStatusComponentsInner;
  }

  @override
  void update(void Function(SystemStatusComponentsInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SystemStatusComponentsInner build() => _build();

  _$SystemStatusComponentsInner _build() {
    final _$result = _$v ??
        _$SystemStatusComponentsInner._(
          name: BuiltValueNullFieldError.checkNotNull(
              name, r'SystemStatusComponentsInner', 'name'),
          kind: BuiltValueNullFieldError.checkNotNull(
              kind, r'SystemStatusComponentsInner', 'kind'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'SystemStatusComponentsInner', 'status'),
          message: message,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
