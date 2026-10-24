// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'compare_row.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$CompareRow extends CompareRow {
  @override
  final String featureCode;
  @override
  final String title;
  @override
  final String? valueUnit;
  @override
  final bool differs;
  @override
  final BuiltList<CompareRowCellsInner> cells;

  factory _$CompareRow([void Function(CompareRowBuilder)? updates]) =>
      (CompareRowBuilder()..update(updates))._build();

  _$CompareRow._(
      {required this.featureCode,
      required this.title,
      this.valueUnit,
      required this.differs,
      required this.cells})
      : super._();
  @override
  CompareRow rebuild(void Function(CompareRowBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  CompareRowBuilder toBuilder() => CompareRowBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is CompareRow &&
        featureCode == other.featureCode &&
        title == other.title &&
        valueUnit == other.valueUnit &&
        differs == other.differs &&
        cells == other.cells;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, valueUnit.hashCode);
    _$hash = $jc(_$hash, differs.hashCode);
    _$hash = $jc(_$hash, cells.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'CompareRow')
          ..add('featureCode', featureCode)
          ..add('title', title)
          ..add('valueUnit', valueUnit)
          ..add('differs', differs)
          ..add('cells', cells))
        .toString();
  }
}

class CompareRowBuilder implements Builder<CompareRow, CompareRowBuilder> {
  _$CompareRow? _$v;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  String? _valueUnit;
  String? get valueUnit => _$this._valueUnit;
  set valueUnit(String? valueUnit) => _$this._valueUnit = valueUnit;

  bool? _differs;
  bool? get differs => _$this._differs;
  set differs(bool? differs) => _$this._differs = differs;

  ListBuilder<CompareRowCellsInner>? _cells;
  ListBuilder<CompareRowCellsInner> get cells =>
      _$this._cells ??= ListBuilder<CompareRowCellsInner>();
  set cells(ListBuilder<CompareRowCellsInner>? cells) => _$this._cells = cells;

  CompareRowBuilder() {
    CompareRow._defaults(this);
  }

  CompareRowBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _featureCode = $v.featureCode;
      _title = $v.title;
      _valueUnit = $v.valueUnit;
      _differs = $v.differs;
      _cells = $v.cells.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(CompareRow other) {
    _$v = other as _$CompareRow;
  }

  @override
  void update(void Function(CompareRowBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  CompareRow build() => _build();

  _$CompareRow _build() {
    _$CompareRow _$result;
    try {
      _$result = _$v ??
          _$CompareRow._(
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'CompareRow', 'featureCode'),
            title: BuiltValueNullFieldError.checkNotNull(
                title, r'CompareRow', 'title'),
            valueUnit: valueUnit,
            differs: BuiltValueNullFieldError.checkNotNull(
                differs, r'CompareRow', 'differs'),
            cells: cells.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'cells';
        cells.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'CompareRow', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
