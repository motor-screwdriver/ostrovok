// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'model_evidence.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ModelEvidence extends ModelEvidence {
  @override
  final String? quote;
  @override
  final String? url;
  @override
  final BuiltMap<String, JsonObject?>? params;
  @override
  final String? recordId;

  factory _$ModelEvidence([void Function(ModelEvidenceBuilder)? updates]) =>
      (ModelEvidenceBuilder()..update(updates))._build();

  _$ModelEvidence._({this.quote, this.url, this.params, this.recordId})
      : super._();
  @override
  ModelEvidence rebuild(void Function(ModelEvidenceBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ModelEvidenceBuilder toBuilder() => ModelEvidenceBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ModelEvidence &&
        quote == other.quote &&
        url == other.url &&
        params == other.params &&
        recordId == other.recordId;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, quote.hashCode);
    _$hash = $jc(_$hash, url.hashCode);
    _$hash = $jc(_$hash, params.hashCode);
    _$hash = $jc(_$hash, recordId.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ModelEvidence')
          ..add('quote', quote)
          ..add('url', url)
          ..add('params', params)
          ..add('recordId', recordId))
        .toString();
  }
}

class ModelEvidenceBuilder
    implements Builder<ModelEvidence, ModelEvidenceBuilder> {
  _$ModelEvidence? _$v;

  String? _quote;
  String? get quote => _$this._quote;
  set quote(String? quote) => _$this._quote = quote;

  String? _url;
  String? get url => _$this._url;
  set url(String? url) => _$this._url = url;

  MapBuilder<String, JsonObject?>? _params;
  MapBuilder<String, JsonObject?> get params =>
      _$this._params ??= MapBuilder<String, JsonObject?>();
  set params(MapBuilder<String, JsonObject?>? params) =>
      _$this._params = params;

  String? _recordId;
  String? get recordId => _$this._recordId;
  set recordId(String? recordId) => _$this._recordId = recordId;

  ModelEvidenceBuilder() {
    ModelEvidence._defaults(this);
  }

  ModelEvidenceBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _quote = $v.quote;
      _url = $v.url;
      _params = $v.params?.toBuilder();
      _recordId = $v.recordId;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ModelEvidence other) {
    _$v = other as _$ModelEvidence;
  }

  @override
  void update(void Function(ModelEvidenceBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ModelEvidence build() => _build();

  _$ModelEvidence _build() {
    _$ModelEvidence _$result;
    try {
      _$result = _$v ??
          _$ModelEvidence._(
            quote: quote,
            url: url,
            params: _params?.build(),
            recordId: recordId,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'params';
        _params?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'ModelEvidence', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
