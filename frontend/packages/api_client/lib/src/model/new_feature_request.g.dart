// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'new_feature_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NewFeatureRequest extends NewFeatureRequest {
  @override
  final String text;
  @override
  final BuiltList<String>? hotelIds;

  factory _$NewFeatureRequest(
          [void Function(NewFeatureRequestBuilder)? updates]) =>
      (NewFeatureRequestBuilder()..update(updates))._build();

  _$NewFeatureRequest._({required this.text, this.hotelIds}) : super._();
  @override
  NewFeatureRequest rebuild(void Function(NewFeatureRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NewFeatureRequestBuilder toBuilder() =>
      NewFeatureRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NewFeatureRequest &&
        text == other.text &&
        hotelIds == other.hotelIds;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, hotelIds.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'NewFeatureRequest')
          ..add('text', text)
          ..add('hotelIds', hotelIds))
        .toString();
  }
}

class NewFeatureRequestBuilder
    implements Builder<NewFeatureRequest, NewFeatureRequestBuilder> {
  _$NewFeatureRequest? _$v;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ListBuilder<String>? _hotelIds;
  ListBuilder<String> get hotelIds =>
      _$this._hotelIds ??= ListBuilder<String>();
  set hotelIds(ListBuilder<String>? hotelIds) => _$this._hotelIds = hotelIds;

  NewFeatureRequestBuilder() {
    NewFeatureRequest._defaults(this);
  }

  NewFeatureRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _text = $v.text;
      _hotelIds = $v.hotelIds?.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(NewFeatureRequest other) {
    _$v = other as _$NewFeatureRequest;
  }

  @override
  void update(void Function(NewFeatureRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NewFeatureRequest build() => _build();

  _$NewFeatureRequest _build() {
    _$NewFeatureRequest _$result;
    try {
      _$result = _$v ??
          _$NewFeatureRequest._(
            text: BuiltValueNullFieldError.checkNotNull(
                text, r'NewFeatureRequest', 'text'),
            hotelIds: _hotelIds?.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'hotelIds';
        _hotelIds?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'NewFeatureRequest', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
