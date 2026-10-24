// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'feature_spec_tool_hints_inner.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$FeatureSpecToolHintsInner extends FeatureSpecToolHintsInner {
  @override
  final String tool;
  @override
  final BuiltMap<String, JsonObject?>? args;
  @override
  final String valuePath;
  @override
  final BuiltMap<String, String>? detailsPaths;
  @override
  final String? transform;
  @override
  final FeatureSpecToolHintsInnerIfNone? ifNone;
  @override
  final String? note;

  factory _$FeatureSpecToolHintsInner(
          [void Function(FeatureSpecToolHintsInnerBuilder)? updates]) =>
      (FeatureSpecToolHintsInnerBuilder()..update(updates))._build();

  _$FeatureSpecToolHintsInner._(
      {required this.tool,
      this.args,
      required this.valuePath,
      this.detailsPaths,
      this.transform,
      this.ifNone,
      this.note})
      : super._();
  @override
  FeatureSpecToolHintsInner rebuild(
          void Function(FeatureSpecToolHintsInnerBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  FeatureSpecToolHintsInnerBuilder toBuilder() =>
      FeatureSpecToolHintsInnerBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is FeatureSpecToolHintsInner &&
        tool == other.tool &&
        args == other.args &&
        valuePath == other.valuePath &&
        detailsPaths == other.detailsPaths &&
        transform == other.transform &&
        ifNone == other.ifNone &&
        note == other.note;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, tool.hashCode);
    _$hash = $jc(_$hash, args.hashCode);
    _$hash = $jc(_$hash, valuePath.hashCode);
    _$hash = $jc(_$hash, detailsPaths.hashCode);
    _$hash = $jc(_$hash, transform.hashCode);
    _$hash = $jc(_$hash, ifNone.hashCode);
    _$hash = $jc(_$hash, note.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'FeatureSpecToolHintsInner')
          ..add('tool', tool)
          ..add('args', args)
          ..add('valuePath', valuePath)
          ..add('detailsPaths', detailsPaths)
          ..add('transform', transform)
          ..add('ifNone', ifNone)
          ..add('note', note))
        .toString();
  }
}

class FeatureSpecToolHintsInnerBuilder
    implements
        Builder<FeatureSpecToolHintsInner, FeatureSpecToolHintsInnerBuilder> {
  _$FeatureSpecToolHintsInner? _$v;

  String? _tool;
  String? get tool => _$this._tool;
  set tool(String? tool) => _$this._tool = tool;

  MapBuilder<String, JsonObject?>? _args;
  MapBuilder<String, JsonObject?> get args =>
      _$this._args ??= MapBuilder<String, JsonObject?>();
  set args(MapBuilder<String, JsonObject?>? args) => _$this._args = args;

  String? _valuePath;
  String? get valuePath => _$this._valuePath;
  set valuePath(String? valuePath) => _$this._valuePath = valuePath;

  MapBuilder<String, String>? _detailsPaths;
  MapBuilder<String, String> get detailsPaths =>
      _$this._detailsPaths ??= MapBuilder<String, String>();
  set detailsPaths(MapBuilder<String, String>? detailsPaths) =>
      _$this._detailsPaths = detailsPaths;

  String? _transform;
  String? get transform => _$this._transform;
  set transform(String? transform) => _$this._transform = transform;

  FeatureSpecToolHintsInnerIfNoneBuilder? _ifNone;
  FeatureSpecToolHintsInnerIfNoneBuilder get ifNone =>
      _$this._ifNone ??= FeatureSpecToolHintsInnerIfNoneBuilder();
  set ifNone(FeatureSpecToolHintsInnerIfNoneBuilder? ifNone) =>
      _$this._ifNone = ifNone;

  String? _note;
  String? get note => _$this._note;
  set note(String? note) => _$this._note = note;

  FeatureSpecToolHintsInnerBuilder() {
    FeatureSpecToolHintsInner._defaults(this);
  }

  FeatureSpecToolHintsInnerBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _tool = $v.tool;
      _args = $v.args?.toBuilder();
      _valuePath = $v.valuePath;
      _detailsPaths = $v.detailsPaths?.toBuilder();
      _transform = $v.transform;
      _ifNone = $v.ifNone?.toBuilder();
      _note = $v.note;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(FeatureSpecToolHintsInner other) {
    _$v = other as _$FeatureSpecToolHintsInner;
  }

  @override
  void update(void Function(FeatureSpecToolHintsInnerBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  FeatureSpecToolHintsInner build() => _build();

  _$FeatureSpecToolHintsInner _build() {
    _$FeatureSpecToolHintsInner _$result;
    try {
      _$result = _$v ??
          _$FeatureSpecToolHintsInner._(
            tool: BuiltValueNullFieldError.checkNotNull(
                tool, r'FeatureSpecToolHintsInner', 'tool'),
            args: _args?.build(),
            valuePath: BuiltValueNullFieldError.checkNotNull(
                valuePath, r'FeatureSpecToolHintsInner', 'valuePath'),
            detailsPaths: _detailsPaths?.build(),
            transform: transform,
            ifNone: _ifNone?.build(),
            note: note,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'args';
        _args?.build();

        _$failedField = 'detailsPaths';
        _detailsPaths?.build();

        _$failedField = 'ifNone';
        _ifNone?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'FeatureSpecToolHintsInner', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
