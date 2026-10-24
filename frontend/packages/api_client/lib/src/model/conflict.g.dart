// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'conflict.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$Conflict extends Conflict {
  @override
  final BuiltList<ConflictValue> values;
  @override
  final String? questionId;

  factory _$Conflict([void Function(ConflictBuilder)? updates]) =>
      (ConflictBuilder()..update(updates))._build();

  _$Conflict._({required this.values, this.questionId}) : super._();
  @override
  Conflict rebuild(void Function(ConflictBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ConflictBuilder toBuilder() => ConflictBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is Conflict &&
        values == other.values &&
        questionId == other.questionId;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, values.hashCode);
    _$hash = $jc(_$hash, questionId.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'Conflict')
          ..add('values', values)
          ..add('questionId', questionId))
        .toString();
  }
}

class ConflictBuilder implements Builder<Conflict, ConflictBuilder> {
  _$Conflict? _$v;

  ListBuilder<ConflictValue>? _values;
  ListBuilder<ConflictValue> get values =>
      _$this._values ??= ListBuilder<ConflictValue>();
  set values(ListBuilder<ConflictValue>? values) => _$this._values = values;

  String? _questionId;
  String? get questionId => _$this._questionId;
  set questionId(String? questionId) => _$this._questionId = questionId;

  ConflictBuilder() {
    Conflict._defaults(this);
  }

  ConflictBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _values = $v.values.toBuilder();
      _questionId = $v.questionId;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(Conflict other) {
    _$v = other as _$Conflict;
  }

  @override
  void update(void Function(ConflictBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  Conflict build() => _build();

  _$Conflict _build() {
    _$Conflict _$result;
    try {
      _$result = _$v ??
          _$Conflict._(
            values: values.build(),
            questionId: questionId,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'values';
        values.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'Conflict', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
