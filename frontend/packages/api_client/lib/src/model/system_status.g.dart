// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'system_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const SystemStatusLlmModeEnum _$systemStatusLlmModeEnum_live =
    const SystemStatusLlmModeEnum._('live');
const SystemStatusLlmModeEnum _$systemStatusLlmModeEnum_record =
    const SystemStatusLlmModeEnum._('record');
const SystemStatusLlmModeEnum _$systemStatusLlmModeEnum_replay =
    const SystemStatusLlmModeEnum._('replay');

SystemStatusLlmModeEnum _$systemStatusLlmModeEnumValueOf(String name) {
  switch (name) {
    case 'live':
      return _$systemStatusLlmModeEnum_live;
    case 'record':
      return _$systemStatusLlmModeEnum_record;
    case 'replay':
      return _$systemStatusLlmModeEnum_replay;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<SystemStatusLlmModeEnum> _$systemStatusLlmModeEnumValues =
    BuiltSet<SystemStatusLlmModeEnum>(const <SystemStatusLlmModeEnum>[
  _$systemStatusLlmModeEnum_live,
  _$systemStatusLlmModeEnum_record,
  _$systemStatusLlmModeEnum_replay,
]);

Serializer<SystemStatusLlmModeEnum> _$systemStatusLlmModeEnumSerializer =
    _$SystemStatusLlmModeEnumSerializer();

class _$SystemStatusLlmModeEnumSerializer
    implements PrimitiveSerializer<SystemStatusLlmModeEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'live': 'live',
    'record': 'record',
    'replay': 'replay',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'live': 'live',
    'record': 'record',
    'replay': 'replay',
  };

  @override
  final Iterable<Type> types = const <Type>[SystemStatusLlmModeEnum];
  @override
  final String wireName = 'SystemStatusLlmModeEnum';

  @override
  Object serialize(Serializers serializers, SystemStatusLlmModeEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  SystemStatusLlmModeEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      SystemStatusLlmModeEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$SystemStatus extends SystemStatus {
  @override
  final SystemStatusLlmModeEnum llmMode;
  @override
  final BuiltList<SystemStatusComponentsInner> components;
  @override
  final DateTime generatedAt;

  factory _$SystemStatus([void Function(SystemStatusBuilder)? updates]) =>
      (SystemStatusBuilder()..update(updates))._build();

  _$SystemStatus._(
      {required this.llmMode,
      required this.components,
      required this.generatedAt})
      : super._();
  @override
  SystemStatus rebuild(void Function(SystemStatusBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SystemStatusBuilder toBuilder() => SystemStatusBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SystemStatus &&
        llmMode == other.llmMode &&
        components == other.components &&
        generatedAt == other.generatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, llmMode.hashCode);
    _$hash = $jc(_$hash, components.hashCode);
    _$hash = $jc(_$hash, generatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SystemStatus')
          ..add('llmMode', llmMode)
          ..add('components', components)
          ..add('generatedAt', generatedAt))
        .toString();
  }
}

class SystemStatusBuilder
    implements Builder<SystemStatus, SystemStatusBuilder> {
  _$SystemStatus? _$v;

  SystemStatusLlmModeEnum? _llmMode;
  SystemStatusLlmModeEnum? get llmMode => _$this._llmMode;
  set llmMode(SystemStatusLlmModeEnum? llmMode) => _$this._llmMode = llmMode;

  ListBuilder<SystemStatusComponentsInner>? _components;
  ListBuilder<SystemStatusComponentsInner> get components =>
      _$this._components ??= ListBuilder<SystemStatusComponentsInner>();
  set components(ListBuilder<SystemStatusComponentsInner>? components) =>
      _$this._components = components;

  DateTime? _generatedAt;
  DateTime? get generatedAt => _$this._generatedAt;
  set generatedAt(DateTime? generatedAt) => _$this._generatedAt = generatedAt;

  SystemStatusBuilder() {
    SystemStatus._defaults(this);
  }

  SystemStatusBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _llmMode = $v.llmMode;
      _components = $v.components.toBuilder();
      _generatedAt = $v.generatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SystemStatus other) {
    _$v = other as _$SystemStatus;
  }

  @override
  void update(void Function(SystemStatusBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SystemStatus build() => _build();

  _$SystemStatus _build() {
    _$SystemStatus _$result;
    try {
      _$result = _$v ??
          _$SystemStatus._(
            llmMode: BuiltValueNullFieldError.checkNotNull(
                llmMode, r'SystemStatus', 'llmMode'),
            components: components.build(),
            generatedAt: BuiltValueNullFieldError.checkNotNull(
                generatedAt, r'SystemStatus', 'generatedAt'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'components';
        components.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'SystemStatus', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
