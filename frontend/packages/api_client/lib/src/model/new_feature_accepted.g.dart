// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'new_feature_accepted.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NewFeatureAccepted extends NewFeatureAccepted {
  @override
  final String requestId;
  @override
  final bool reused;
  @override
  final String? featureCode;

  factory _$NewFeatureAccepted(
          [void Function(NewFeatureAcceptedBuilder)? updates]) =>
      (NewFeatureAcceptedBuilder()..update(updates))._build();

  _$NewFeatureAccepted._(
      {required this.requestId, required this.reused, this.featureCode})
      : super._();
  @override
  NewFeatureAccepted rebuild(
          void Function(NewFeatureAcceptedBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NewFeatureAcceptedBuilder toBuilder() =>
      NewFeatureAcceptedBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NewFeatureAccepted &&
        requestId == other.requestId &&
        reused == other.reused &&
        featureCode == other.featureCode;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, requestId.hashCode);
    _$hash = $jc(_$hash, reused.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'NewFeatureAccepted')
          ..add('requestId', requestId)
          ..add('reused', reused)
          ..add('featureCode', featureCode))
        .toString();
  }
}

class NewFeatureAcceptedBuilder
    implements Builder<NewFeatureAccepted, NewFeatureAcceptedBuilder> {
  _$NewFeatureAccepted? _$v;

  String? _requestId;
  String? get requestId => _$this._requestId;
  set requestId(String? requestId) => _$this._requestId = requestId;

  bool? _reused;
  bool? get reused => _$this._reused;
  set reused(bool? reused) => _$this._reused = reused;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  NewFeatureAcceptedBuilder() {
    NewFeatureAccepted._defaults(this);
  }

  NewFeatureAcceptedBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _requestId = $v.requestId;
      _reused = $v.reused;
      _featureCode = $v.featureCode;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(NewFeatureAccepted other) {
    _$v = other as _$NewFeatureAccepted;
  }

  @override
  void update(void Function(NewFeatureAcceptedBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NewFeatureAccepted build() => _build();

  _$NewFeatureAccepted _build() {
    final _$result = _$v ??
        _$NewFeatureAccepted._(
          requestId: BuiltValueNullFieldError.checkNotNull(
              requestId, r'NewFeatureAccepted', 'requestId'),
          reused: BuiltValueNullFieldError.checkNotNull(
              reused, r'NewFeatureAccepted', 'reused'),
          featureCode: featureCode,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
