// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ask_turn.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AskTurn extends AskTurn {
  @override
  final String question;
  @override
  final String answer;

  factory _$AskTurn([void Function(AskTurnBuilder)? updates]) =>
      (AskTurnBuilder()..update(updates))._build();

  _$AskTurn._({required this.question, required this.answer}) : super._();
  @override
  AskTurn rebuild(void Function(AskTurnBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AskTurnBuilder toBuilder() => AskTurnBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AskTurn &&
        question == other.question &&
        answer == other.answer;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, question.hashCode);
    _$hash = $jc(_$hash, answer.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AskTurn')
          ..add('question', question)
          ..add('answer', answer))
        .toString();
  }
}

class AskTurnBuilder implements Builder<AskTurn, AskTurnBuilder> {
  _$AskTurn? _$v;

  String? _question;
  String? get question => _$this._question;
  set question(String? question) => _$this._question = question;

  String? _answer;
  String? get answer => _$this._answer;
  set answer(String? answer) => _$this._answer = answer;

  AskTurnBuilder() {
    AskTurn._defaults(this);
  }

  AskTurnBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _question = $v.question;
      _answer = $v.answer;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AskTurn other) {
    _$v = other as _$AskTurn;
  }

  @override
  void update(void Function(AskTurnBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AskTurn build() => _build();

  _$AskTurn _build() {
    final _$result = _$v ??
        _$AskTurn._(
          question: BuiltValueNullFieldError.checkNotNull(
              question, r'AskTurn', 'question'),
          answer: BuiltValueNullFieldError.checkNotNull(
              answer, r'AskTurn', 'answer'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
