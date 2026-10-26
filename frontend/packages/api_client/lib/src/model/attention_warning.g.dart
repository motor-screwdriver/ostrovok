// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attention_warning.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AttentionWarning extends AttentionWarning {
  @override
  final String featureCode;
  @override
  final String title;

  factory _$AttentionWarning(
          [void Function(AttentionWarningBuilder)? updates]) =>
      (AttentionWarningBuilder()..update(updates))._build();

  _$AttentionWarning._({required this.featureCode, required this.title})
      : super._();
  @override
  AttentionWarning rebuild(void Function(AttentionWarningBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AttentionWarningBuilder toBuilder() =>
      AttentionWarningBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AttentionWarning &&
        featureCode == other.featureCode &&
        title == other.title;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AttentionWarning')
          ..add('featureCode', featureCode)
          ..add('title', title))
        .toString();
  }
}

class AttentionWarningBuilder
    implements Builder<AttentionWarning, AttentionWarningBuilder> {
  _$AttentionWarning? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  AttentionWarningBuilder() {
    AttentionWarning._defaults(this);
  }

  AttentionWarningBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AttentionWarning other) {
    _$v = other as _$AttentionWarning;
  }

  @override
  void update(void Function(AttentionWarningBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AttentionWarning build() => _build();

  _$AttentionWarning _build() {
    final _$result = _$v ??
        _$AttentionWarning._(
          featureCode: BuiltValueNullFieldError.checkNotNull(
              featureCode, r'AttentionWarning', 'featureCode'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'AttentionWarning', 'title'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
