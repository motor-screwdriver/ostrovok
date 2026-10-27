// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'rooms_form.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$RoomsForm extends RoomsForm {
  @override
  final BuiltList<RoomsFormSidesInner> sides;

  factory _$RoomsForm([void Function(RoomsFormBuilder)? updates]) =>
      (RoomsFormBuilder()..update(updates))._build();

  _$RoomsForm._({required this.sides}) : super._();
  @override
  RoomsForm rebuild(void Function(RoomsFormBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  RoomsFormBuilder toBuilder() => RoomsFormBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is RoomsForm && sides == other.sides;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, sides.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'RoomsForm')..add('sides', sides))
        .toString();
  }
}

class RoomsFormBuilder implements Builder<RoomsForm, RoomsFormBuilder> {
  _$RoomsForm? _$v;

  ListBuilder<RoomsFormSidesInner>? _sides;
  ListBuilder<RoomsFormSidesInner> get sides =>
      _$this._sides ??= ListBuilder<RoomsFormSidesInner>();
  set sides(ListBuilder<RoomsFormSidesInner>? sides) => _$this._sides = sides;

  RoomsFormBuilder() {
    RoomsForm._defaults(this);
  }

  RoomsFormBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _sides = $v.sides.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(RoomsForm other) {
    _$v = other as _$RoomsForm;
  }

  @override
  void update(void Function(RoomsFormBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  RoomsForm build() => _build();

  _$RoomsForm _build() {
    _$RoomsForm _$result;
    try {
      _$result = _$v ??
          _$RoomsForm._(
            sides: sides.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'sides';
        sides.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'RoomsForm', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
