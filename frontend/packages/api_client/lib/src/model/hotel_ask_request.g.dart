// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotel_ask_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelAskRequest extends HotelAskRequest {
  @override
  final String question;
  @override
  final BuiltList<AskTurn>? history;

  factory _$HotelAskRequest([void Function(HotelAskRequestBuilder)? updates]) =>
      (HotelAskRequestBuilder()..update(updates))._build();

  _$HotelAskRequest._({required this.question, this.history}) : super._();
  @override
  HotelAskRequest rebuild(void Function(HotelAskRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelAskRequestBuilder toBuilder() => HotelAskRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelAskRequest &&
        question == other.question &&
        history == other.history;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, question.hashCode);
    _$hash = $jc(_$hash, history.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelAskRequest')
          ..add('question', question)
          ..add('history', history))
        .toString();
  }
}

class HotelAskRequestBuilder
    implements Builder<HotelAskRequest, HotelAskRequestBuilder> {
  _$HotelAskRequest? _$v;

  String? _question;
  String? get question => _$this._question;
  set question(String? question) => _$this._question = question;

  ListBuilder<AskTurn>? _history;
  ListBuilder<AskTurn> get history =>
      _$this._history ??= ListBuilder<AskTurn>();
  set history(ListBuilder<AskTurn>? history) => _$this._history = history;

  HotelAskRequestBuilder() {
    HotelAskRequest._defaults(this);
  }

  HotelAskRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _question = $v.question;
      _history = $v.history?.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelAskRequest other) {
    _$v = other as _$HotelAskRequest;
  }

  @override
  void update(void Function(HotelAskRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelAskRequest build() => _build();

  _$HotelAskRequest _build() {
    _$HotelAskRequest _$result;
    try {
      _$result = _$v ??
          _$HotelAskRequest._(
            question: BuiltValueNullFieldError.checkNotNull(
                question, r'HotelAskRequest', 'question'),
            history: _history?.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'history';
        _history?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelAskRequest', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
