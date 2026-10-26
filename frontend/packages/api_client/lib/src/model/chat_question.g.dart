// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'chat_question.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ChatQuestion extends ChatQuestion {
  @override
  final String question;
  @override
  final int timesAsked;
  @override
  final DateTime lastAt;

  factory _$ChatQuestion([void Function(ChatQuestionBuilder)? updates]) =>
      (ChatQuestionBuilder()..update(updates))._build();

  _$ChatQuestion._(
      {required this.question, required this.timesAsked, required this.lastAt})
      : super._();
  @override
  ChatQuestion rebuild(void Function(ChatQuestionBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ChatQuestionBuilder toBuilder() => ChatQuestionBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ChatQuestion &&
        question == other.question &&
        timesAsked == other.timesAsked &&
        lastAt == other.lastAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, question.hashCode);
    _$hash = $jc(_$hash, timesAsked.hashCode);
    _$hash = $jc(_$hash, lastAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ChatQuestion')
          ..add('question', question)
          ..add('timesAsked', timesAsked)
          ..add('lastAt', lastAt))
        .toString();
  }
}

class ChatQuestionBuilder
    implements Builder<ChatQuestion, ChatQuestionBuilder> {
  _$ChatQuestion? _$v;

  String? _question;
  String? get question => _$this._question;
  set question(String? question) => _$this._question = question;

  int? _timesAsked;
  int? get timesAsked => _$this._timesAsked;
  set timesAsked(int? timesAsked) => _$this._timesAsked = timesAsked;

  DateTime? _lastAt;
  DateTime? get lastAt => _$this._lastAt;
  set lastAt(DateTime? lastAt) => _$this._lastAt = lastAt;

  ChatQuestionBuilder() {
    ChatQuestion._defaults(this);
  }

  ChatQuestionBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _question = $v.question;
      _timesAsked = $v.timesAsked;
      _lastAt = $v.lastAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ChatQuestion other) {
    _$v = other as _$ChatQuestion;
  }

  @override
  void update(void Function(ChatQuestionBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ChatQuestion build() => _build();

  _$ChatQuestion _build() {
    final _$result = _$v ??
        _$ChatQuestion._(
          question: BuiltValueNullFieldError.checkNotNull(
              question, r'ChatQuestion', 'question'),
          timesAsked: BuiltValueNullFieldError.checkNotNull(
              timesAsked, r'ChatQuestion', 'timesAsked'),
          lastAt: BuiltValueNullFieldError.checkNotNull(
              lastAt, r'ChatQuestion', 'lastAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
