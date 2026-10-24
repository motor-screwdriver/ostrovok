// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotelier_answer.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelierAnswer extends HotelierAnswer {
  @override
  final String text;

  factory _$HotelierAnswer([void Function(HotelierAnswerBuilder)? updates]) =>
      (HotelierAnswerBuilder()..update(updates))._build();

  _$HotelierAnswer._({required this.text}) : super._();
  @override
  HotelierAnswer rebuild(void Function(HotelierAnswerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelierAnswerBuilder toBuilder() => HotelierAnswerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelierAnswer && text == other.text;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelierAnswer')..add('text', text))
        .toString();
  }
}

class HotelierAnswerBuilder
    implements Builder<HotelierAnswer, HotelierAnswerBuilder> {
  _$HotelierAnswer? _$v;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  HotelierAnswerBuilder() {
    HotelierAnswer._defaults(this);
  }

  HotelierAnswerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _text = $v.text;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelierAnswer other) {
    _$v = other as _$HotelierAnswer;
  }

  @override
  void update(void Function(HotelierAnswerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelierAnswer build() => _build();

  _$HotelierAnswer _build() {
    final _$result = _$v ??
        _$HotelierAnswer._(
          text: BuiltValueNullFieldError.checkNotNull(
              text, r'HotelierAnswer', 'text'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
