// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotel_ask_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const HotelAskResponseGeneratedByEnum _$hotelAskResponseGeneratedByEnum_llm =
    const HotelAskResponseGeneratedByEnum._('llm');
const HotelAskResponseGeneratedByEnum
    _$hotelAskResponseGeneratedByEnum_cassette =
    const HotelAskResponseGeneratedByEnum._('cassette');
const HotelAskResponseGeneratedByEnum
    _$hotelAskResponseGeneratedByEnum_fallback =
    const HotelAskResponseGeneratedByEnum._('fallback');

HotelAskResponseGeneratedByEnum _$hotelAskResponseGeneratedByEnumValueOf(
    String name) {
  switch (name) {
    case 'llm':
      return _$hotelAskResponseGeneratedByEnum_llm;
    case 'cassette':
      return _$hotelAskResponseGeneratedByEnum_cassette;
    case 'fallback':
      return _$hotelAskResponseGeneratedByEnum_fallback;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HotelAskResponseGeneratedByEnum>
    _$hotelAskResponseGeneratedByEnumValues = BuiltSet<
        HotelAskResponseGeneratedByEnum>(const <HotelAskResponseGeneratedByEnum>[
  _$hotelAskResponseGeneratedByEnum_llm,
  _$hotelAskResponseGeneratedByEnum_cassette,
  _$hotelAskResponseGeneratedByEnum_fallback,
]);

Serializer<HotelAskResponseGeneratedByEnum>
    _$hotelAskResponseGeneratedByEnumSerializer =
    _$HotelAskResponseGeneratedByEnumSerializer();

class _$HotelAskResponseGeneratedByEnumSerializer
    implements PrimitiveSerializer<HotelAskResponseGeneratedByEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'llm': 'llm',
    'cassette': 'cassette',
    'fallback': 'fallback',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'llm': 'llm',
    'cassette': 'cassette',
    'fallback': 'fallback',
  };

  @override
  final Iterable<Type> types = const <Type>[HotelAskResponseGeneratedByEnum];
  @override
  final String wireName = 'HotelAskResponseGeneratedByEnum';

  @override
  Object serialize(
          Serializers serializers, HotelAskResponseGeneratedByEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HotelAskResponseGeneratedByEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HotelAskResponseGeneratedByEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$HotelAskResponse extends HotelAskResponse {
  @override
  final String hotelId;
  @override
  final String question;
  @override
  final String answer;
  @override
  final HotelAskResponseGeneratedByEnum generatedBy;
  @override
  final BuiltList<AskedFact> facts;

  factory _$HotelAskResponse(
          [void Function(HotelAskResponseBuilder)? updates]) =>
      (HotelAskResponseBuilder()..update(updates))._build();

  _$HotelAskResponse._(
      {required this.hotelId,
      required this.question,
      required this.answer,
      required this.generatedBy,
      required this.facts})
      : super._();
  @override
  HotelAskResponse rebuild(void Function(HotelAskResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelAskResponseBuilder toBuilder() =>
      HotelAskResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelAskResponse &&
        hotelId == other.hotelId &&
        question == other.question &&
        answer == other.answer &&
        generatedBy == other.generatedBy &&
        facts == other.facts;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, hotelId.hashCode);
    _$hash = $jc(_$hash, question.hashCode);
    _$hash = $jc(_$hash, answer.hashCode);
    _$hash = $jc(_$hash, generatedBy.hashCode);
    _$hash = $jc(_$hash, facts.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelAskResponse')
          ..add('hotelId', hotelId)
          ..add('question', question)
          ..add('answer', answer)
          ..add('generatedBy', generatedBy)
          ..add('facts', facts))
        .toString();
  }
}

class HotelAskResponseBuilder
    implements Builder<HotelAskResponse, HotelAskResponseBuilder> {
  _$HotelAskResponse? _$v;

  String? _hotelId;
  String? get hotelId => _$this._hotelId;
  set hotelId(String? hotelId) => _$this._hotelId = hotelId;

  String? _question;
  String? get question => _$this._question;
  set question(String? question) => _$this._question = question;

  String? _answer;
  String? get answer => _$this._answer;
  set answer(String? answer) => _$this._answer = answer;

  HotelAskResponseGeneratedByEnum? _generatedBy;
  HotelAskResponseGeneratedByEnum? get generatedBy => _$this._generatedBy;
  set generatedBy(HotelAskResponseGeneratedByEnum? generatedBy) =>
      _$this._generatedBy = generatedBy;

  ListBuilder<AskedFact>? _facts;
  ListBuilder<AskedFact> get facts =>
      _$this._facts ??= ListBuilder<AskedFact>();
  set facts(ListBuilder<AskedFact>? facts) => _$this._facts = facts;

  HotelAskResponseBuilder() {
    HotelAskResponse._defaults(this);
  }

  HotelAskResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _hotelId = $v.hotelId;
      _question = $v.question;
      _answer = $v.answer;
      _generatedBy = $v.generatedBy;
      _facts = $v.facts.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelAskResponse other) {
    _$v = other as _$HotelAskResponse;
  }

  @override
  void update(void Function(HotelAskResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelAskResponse build() => _build();

  _$HotelAskResponse _build() {
    _$HotelAskResponse _$result;
    try {
      _$result = _$v ??
          _$HotelAskResponse._(
            hotelId: BuiltValueNullFieldError.checkNotNull(
                hotelId, r'HotelAskResponse', 'hotelId'),
            question: BuiltValueNullFieldError.checkNotNull(
                question, r'HotelAskResponse', 'question'),
            answer: BuiltValueNullFieldError.checkNotNull(
                answer, r'HotelAskResponse', 'answer'),
            generatedBy: BuiltValueNullFieldError.checkNotNull(
                generatedBy, r'HotelAskResponse', 'generatedBy'),
            facts: facts.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'facts';
        facts.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelAskResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
