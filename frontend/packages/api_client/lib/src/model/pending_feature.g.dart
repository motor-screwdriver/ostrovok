// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'pending_feature.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_proposed =
    const PendingFeatureStatusEnum._('proposed');
const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_creating =
    const PendingFeatureStatusEnum._('creating');
const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_computing =
    const PendingFeatureStatusEnum._('computing');
const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_ready =
    const PendingFeatureStatusEnum._('ready');
const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_rejected =
    const PendingFeatureStatusEnum._('rejected');
const PendingFeatureStatusEnum _$pendingFeatureStatusEnum_failed =
    const PendingFeatureStatusEnum._('failed');

PendingFeatureStatusEnum _$pendingFeatureStatusEnumValueOf(String name) {
  switch (name) {
    case 'proposed':
      return _$pendingFeatureStatusEnum_proposed;
    case 'creating':
      return _$pendingFeatureStatusEnum_creating;
    case 'computing':
      return _$pendingFeatureStatusEnum_computing;
    case 'ready':
      return _$pendingFeatureStatusEnum_ready;
    case 'rejected':
      return _$pendingFeatureStatusEnum_rejected;
    case 'failed':
      return _$pendingFeatureStatusEnum_failed;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<PendingFeatureStatusEnum> _$pendingFeatureStatusEnumValues =
    BuiltSet<PendingFeatureStatusEnum>(const <PendingFeatureStatusEnum>[
  _$pendingFeatureStatusEnum_proposed,
  _$pendingFeatureStatusEnum_creating,
  _$pendingFeatureStatusEnum_computing,
  _$pendingFeatureStatusEnum_ready,
  _$pendingFeatureStatusEnum_rejected,
  _$pendingFeatureStatusEnum_failed,
]);

Serializer<PendingFeatureStatusEnum> _$pendingFeatureStatusEnumSerializer =
    _$PendingFeatureStatusEnumSerializer();

class _$PendingFeatureStatusEnumSerializer
    implements PrimitiveSerializer<PendingFeatureStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'proposed': 'proposed',
    'creating': 'creating',
    'computing': 'computing',
    'ready': 'ready',
    'rejected': 'rejected',
    'failed': 'failed',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'proposed': 'proposed',
    'creating': 'creating',
    'computing': 'computing',
    'ready': 'ready',
    'rejected': 'rejected',
    'failed': 'failed',
  };

  @override
  final Iterable<Type> types = const <Type>[PendingFeatureStatusEnum];
  @override
  final String wireName = 'PendingFeatureStatusEnum';

  @override
  Object serialize(Serializers serializers, PendingFeatureStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  PendingFeatureStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      PendingFeatureStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$PendingFeature extends PendingFeature {
  @override
  final String text;
  @override
  final String? requestId;
  @override
  final String? featureCode;
  @override
  final PendingFeatureStatusEnum status;
  @override
  final String? message;

  factory _$PendingFeature([void Function(PendingFeatureBuilder)? updates]) =>
      (PendingFeatureBuilder()..update(updates))._build();

  _$PendingFeature._(
      {required this.text,
      this.requestId,
      this.featureCode,
      required this.status,
      this.message})
      : super._();
  @override
  PendingFeature rebuild(void Function(PendingFeatureBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  PendingFeatureBuilder toBuilder() => PendingFeatureBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is PendingFeature &&
        text == other.text &&
        requestId == other.requestId &&
        featureCode == other.featureCode &&
        status == other.status &&
        message == other.message;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, requestId.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, message.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'PendingFeature')
          ..add('text', text)
          ..add('requestId', requestId)
          ..add('featureCode', featureCode)
          ..add('status', status)
          ..add('message', message))
        .toString();
  }
}

class PendingFeatureBuilder
    implements Builder<PendingFeature, PendingFeatureBuilder> {
  _$PendingFeature? _$v;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  String? _requestId;
  String? get requestId => _$this._requestId;
  set requestId(String? requestId) => _$this._requestId = requestId;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  PendingFeatureStatusEnum? _status;
  PendingFeatureStatusEnum? get status => _$this._status;
  set status(PendingFeatureStatusEnum? status) => _$this._status = status;

  String? _message;
  String? get message => _$this._message;
  set message(String? message) => _$this._message = message;

  PendingFeatureBuilder() {
    PendingFeature._defaults(this);
  }

  PendingFeatureBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _text = $v.text;
      _requestId = $v.requestId;
      _featureCode = $v.featureCode;
      _status = $v.status;
      _message = $v.message;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(PendingFeature other) {
    _$v = other as _$PendingFeature;
  }

  @override
  void update(void Function(PendingFeatureBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  PendingFeature build() => _build();

  _$PendingFeature _build() {
    final _$result = _$v ??
        _$PendingFeature._(
          text: BuiltValueNullFieldError.checkNotNull(
              text, r'PendingFeature', 'text'),
          requestId: requestId,
          featureCode: featureCode,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'PendingFeature', 'status'),
          message: message,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
