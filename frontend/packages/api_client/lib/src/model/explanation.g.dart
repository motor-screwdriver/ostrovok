// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'explanation.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const ExplanationGeneratedByEnum _$explanationGeneratedByEnum_llm =
    const ExplanationGeneratedByEnum._('llm');
const ExplanationGeneratedByEnum _$explanationGeneratedByEnum_cassette =
    const ExplanationGeneratedByEnum._('cassette');
const ExplanationGeneratedByEnum _$explanationGeneratedByEnum_template =
    const ExplanationGeneratedByEnum._('template');

ExplanationGeneratedByEnum _$explanationGeneratedByEnumValueOf(String name) {
  switch (name) {
    case 'llm':
      return _$explanationGeneratedByEnum_llm;
    case 'cassette':
      return _$explanationGeneratedByEnum_cassette;
    case 'template':
      return _$explanationGeneratedByEnum_template;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<ExplanationGeneratedByEnum> _$explanationGeneratedByEnumValues =
    BuiltSet<ExplanationGeneratedByEnum>(const <ExplanationGeneratedByEnum>[
  _$explanationGeneratedByEnum_llm,
  _$explanationGeneratedByEnum_cassette,
  _$explanationGeneratedByEnum_template,
]);

Serializer<ExplanationGeneratedByEnum> _$explanationGeneratedByEnumSerializer =
    _$ExplanationGeneratedByEnumSerializer();

class _$ExplanationGeneratedByEnumSerializer
    implements PrimitiveSerializer<ExplanationGeneratedByEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'llm': 'llm',
    'cassette': 'cassette',
    'template': 'template',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'llm': 'llm',
    'cassette': 'cassette',
    'template': 'template',
  };

  @override
  final Iterable<Type> types = const <Type>[ExplanationGeneratedByEnum];
  @override
  final String wireName = 'ExplanationGeneratedByEnum';

  @override
  Object serialize(Serializers serializers, ExplanationGeneratedByEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  ExplanationGeneratedByEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      ExplanationGeneratedByEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$Explanation extends Explanation {
  @override
  final String text;
  @override
  final BuiltList<ExplanationSentence> sentences;
  @override
  final ExplanationGeneratedByEnum generatedBy;

  factory _$Explanation([void Function(ExplanationBuilder)? updates]) =>
      (ExplanationBuilder()..update(updates))._build();

  _$Explanation._(
      {required this.text, required this.sentences, required this.generatedBy})
      : super._();
  @override
  Explanation rebuild(void Function(ExplanationBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ExplanationBuilder toBuilder() => ExplanationBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Explanation &&
        text == other.text &&
        sentences == other.sentences &&
        generatedBy == other.generatedBy;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, sentences.hashCode);
    _$hash = $jc(_$hash, generatedBy.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Explanation')
          ..add('text', text)
          ..add('sentences', sentences)
          ..add('generatedBy', generatedBy))
        .toString();
  }
}

class ExplanationBuilder implements Builder<Explanation, ExplanationBuilder> {
  _$Explanation? _$v;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ListBuilder<ExplanationSentence>? _sentences;
  ListBuilder<ExplanationSentence> get sentences =>
      _$this._sentences ??= ListBuilder<ExplanationSentence>();
  set sentences(ListBuilder<ExplanationSentence>? sentences) =>
      _$this._sentences = sentences;

  ExplanationGeneratedByEnum? _generatedBy;
  ExplanationGeneratedByEnum? get generatedBy => _$this._generatedBy;
  set generatedBy(ExplanationGeneratedByEnum? generatedBy) =>
      _$this._generatedBy = generatedBy;

  ExplanationBuilder() {
    Explanation._defaults(this);
  }

  ExplanationBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _text = $v.text;
      _sentences = $v.sentences.toBuilder();
      _generatedBy = $v.generatedBy;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Explanation other) {
    _$v = other as _$Explanation;
  }

  @override
  void update(void Function(ExplanationBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Explanation build() => _build();

  _$Explanation _build() {
    _$Explanation _$result;
    try {
      _$result = _$v ??
          _$Explanation._(
            text: BuiltValueNullFieldError.checkNotNull(
                text, r'Explanation', 'text'),
            sentences: sentences.build(),
            generatedBy: BuiltValueNullFieldError.checkNotNull(
                generatedBy, r'Explanation', 'generatedBy'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'sentences';
        sentences.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'Explanation', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
