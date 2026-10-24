// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'explanation_sentence.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ExplanationSentence extends ExplanationSentence {
  @override
  final String text;
  @override
  final BuiltList<String> observationIds;

  factory _$ExplanationSentence(
          [void Function(ExplanationSentenceBuilder)? updates]) =>
      (ExplanationSentenceBuilder()..update(updates))._build();

  _$ExplanationSentence._({required this.text, required this.observationIds})
      : super._();
  @override
  ExplanationSentence rebuild(
          void Function(ExplanationSentenceBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ExplanationSentenceBuilder toBuilder() =>
      ExplanationSentenceBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ExplanationSentence &&
        text == other.text &&
        observationIds == other.observationIds;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, observationIds.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ExplanationSentence')
          ..add('text', text)
          ..add('observationIds', observationIds))
        .toString();
  }
}

class ExplanationSentenceBuilder
    implements Builder<ExplanationSentence, ExplanationSentenceBuilder> {
  _$ExplanationSentence? _$v;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ListBuilder<String>? _observationIds;
  ListBuilder<String> get observationIds =>
      _$this._observationIds ??= ListBuilder<String>();
  set observationIds(ListBuilder<String>? observationIds) =>
      _$this._observationIds = observationIds;

  ExplanationSentenceBuilder() {
    ExplanationSentence._defaults(this);
  }

  ExplanationSentenceBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _text = $v.text;
      _observationIds = $v.observationIds.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ExplanationSentence other) {
    _$v = other as _$ExplanationSentence;
  }

  @override
  void update(void Function(ExplanationSentenceBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ExplanationSentence build() => _build();

  _$ExplanationSentence _build() {
    _$ExplanationSentence _$result;
    try {
      _$result = _$v ??
          _$ExplanationSentence._(
            text: BuiltValueNullFieldError.checkNotNull(
                text, r'ExplanationSentence', 'text'),
            observationIds: observationIds.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'observationIds';
        observationIds.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'ExplanationSentence', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
