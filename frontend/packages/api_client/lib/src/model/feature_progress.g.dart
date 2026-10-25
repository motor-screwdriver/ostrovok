// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_progress.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const FeatureProgressStatusEnum _$featureProgressStatusEnum_creating =
    const FeatureProgressStatusEnum._('creating');
const FeatureProgressStatusEnum _$featureProgressStatusEnum_computing =
    const FeatureProgressStatusEnum._('computing');
const FeatureProgressStatusEnum _$featureProgressStatusEnum_ready =
    const FeatureProgressStatusEnum._('ready');
const FeatureProgressStatusEnum _$featureProgressStatusEnum_rejected =
    const FeatureProgressStatusEnum._('rejected');
const FeatureProgressStatusEnum _$featureProgressStatusEnum_failed =
    const FeatureProgressStatusEnum._('failed');

FeatureProgressStatusEnum _$featureProgressStatusEnumValueOf(String name) {
  switch (name) {
    case 'creating':
      return _$featureProgressStatusEnum_creating;
    case 'computing':
      return _$featureProgressStatusEnum_computing;
    case 'ready':
      return _$featureProgressStatusEnum_ready;
    case 'rejected':
      return _$featureProgressStatusEnum_rejected;
    case 'failed':
      return _$featureProgressStatusEnum_failed;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<FeatureProgressStatusEnum> _$featureProgressStatusEnumValues =
    BuiltSet<FeatureProgressStatusEnum>(const <FeatureProgressStatusEnum>[
  _$featureProgressStatusEnum_creating,
  _$featureProgressStatusEnum_computing,
  _$featureProgressStatusEnum_ready,
  _$featureProgressStatusEnum_rejected,
  _$featureProgressStatusEnum_failed,
]);

Serializer<FeatureProgressStatusEnum> _$featureProgressStatusEnumSerializer =
    _$FeatureProgressStatusEnumSerializer();

class _$FeatureProgressStatusEnumSerializer
    implements PrimitiveSerializer<FeatureProgressStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'creating': 'creating',
    'computing': 'computing',
    'ready': 'ready',
    'rejected': 'rejected',
    'failed': 'failed',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'creating': 'creating',
    'computing': 'computing',
    'ready': 'ready',
    'rejected': 'rejected',
    'failed': 'failed',
  };

  @override
  final Iterable<Type> types = const <Type>[FeatureProgressStatusEnum];
  @override
  final String wireName = 'FeatureProgressStatusEnum';

  @override
  Object serialize(Serializers serializers, FeatureProgressStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  FeatureProgressStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      FeatureProgressStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$FeatureProgress extends FeatureProgress {
  @override
  final String requestId;
  @override
  final FeatureProgressStatusEnum status;
  @override
  final String? featureCode;
  @override
  final FeatureSpec? spec;
  @override
  final String? reason;
  @override
  final int total;
  @override
  final int done;
  @override
  final int failed;
  @override
  final num? coverage;

  factory _$FeatureProgress([void Function(FeatureProgressBuilder)? updates]) =>
      (FeatureProgressBuilder()..update(updates))._build();

  _$FeatureProgress._(
      {required this.requestId,
      required this.status,
      this.featureCode,
      this.spec,
      this.reason,
      required this.total,
      required this.done,
      required this.failed,
      this.coverage})
      : super._();
  @override
  FeatureProgress rebuild(void Function(FeatureProgressBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureProgressBuilder toBuilder() => FeatureProgressBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureProgress &&
        requestId == other.requestId &&
        status == other.status &&
        featureCode == other.featureCode &&
        spec == other.spec &&
        reason == other.reason &&
        total == other.total &&
        done == other.done &&
        failed == other.failed &&
        coverage == other.coverage;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, requestId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, spec.hashCode);
    _$hash = $jc(_$hash, reason.hashCode);
    _$hash = $jc(_$hash, total.hashCode);
    _$hash = $jc(_$hash, done.hashCode);
    _$hash = $jc(_$hash, failed.hashCode);
    _$hash = $jc(_$hash, coverage.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureProgress')
          ..add('requestId', requestId)
          ..add('status', status)
          ..add('featureCode', featureCode)
          ..add('spec', spec)
          ..add('reason', reason)
          ..add('total', total)
          ..add('done', done)
          ..add('failed', failed)
          ..add('coverage', coverage))
        .toString();
  }
}

class FeatureProgressBuilder
    implements Builder<FeatureProgress, FeatureProgressBuilder> {
  _$FeatureProgress? _$v;

  String? _requestId;
  String? get requestId => _$this._requestId;
  set requestId(String? requestId) => _$this._requestId = requestId;

  FeatureProgressStatusEnum? _status;
  FeatureProgressStatusEnum? get status => _$this._status;
  set status(FeatureProgressStatusEnum? status) => _$this._status = status;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  FeatureSpecBuilder? _spec;
  FeatureSpecBuilder get spec => _$this._spec ??= FeatureSpecBuilder();
  set spec(FeatureSpecBuilder? spec) => _$this._spec = spec;

  String? _reason;
  String? get reason => _$this._reason;
  set reason(String? reason) => _$this._reason = reason;

  int? _total;
  int? get total => _$this._total;
  set total(int? total) => _$this._total = total;

  int? _done;
  int? get done => _$this._done;
  set done(int? done) => _$this._done = done;

  int? _failed;
  int? get failed => _$this._failed;
  set failed(int? failed) => _$this._failed = failed;

  num? _coverage;
  num? get coverage => _$this._coverage;
  set coverage(num? coverage) => _$this._coverage = coverage;

  FeatureProgressBuilder() {
    FeatureProgress._defaults(this);
  }

  FeatureProgressBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _requestId = $v.requestId;
      _status = $v.status;
      _featureCode = $v.featureCode;
      _spec = $v.spec?.toBuilder();
      _reason = $v.reason;
      _total = $v.total;
      _done = $v.done;
      _failed = $v.failed;
      _coverage = $v.coverage;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureProgress other) {
    _$v = other as _$FeatureProgress;
  }

  @override
  void update(void Function(FeatureProgressBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureProgress build() => _build();

  _$FeatureProgress _build() {
    _$FeatureProgress _$result;
    try {
      _$result = _$v ??
          _$FeatureProgress._(
            requestId: BuiltValueNullFieldError.checkNotNull(
                requestId, r'FeatureProgress', 'requestId'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'FeatureProgress', 'status'),
            featureCode: featureCode,
            spec: _spec?.build(),
            reason: reason,
            total: BuiltValueNullFieldError.checkNotNull(
                total, r'FeatureProgress', 'total'),
            done: BuiltValueNullFieldError.checkNotNull(
                done, r'FeatureProgress', 'done'),
            failed: BuiltValueNullFieldError.checkNotNull(
                failed, r'FeatureProgress', 'failed'),
            coverage: coverage,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'spec';
        _spec?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureProgress', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
