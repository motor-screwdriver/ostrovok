// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotelier_passport.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$HotelierPassport extends HotelierPassport {
  @override
  final HotelierPassportReadiness readiness;
  @override
  final BuiltList<MissedQuery> missedQueries;
  @override
  final BuiltList<ChatQuestion> chatQuestions;

  factory _$HotelierPassport(
          [void Function(HotelierPassportBuilder)? updates]) =>
      (HotelierPassportBuilder()..update(updates))._build();

  _$HotelierPassport._(
      {required this.readiness,
      required this.missedQueries,
      required this.chatQuestions})
      : super._();
  @override
  HotelierPassport rebuild(void Function(HotelierPassportBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelierPassportBuilder toBuilder() =>
      HotelierPassportBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelierPassport &&
        readiness == other.readiness &&
        missedQueries == other.missedQueries &&
        chatQuestions == other.chatQuestions;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, readiness.hashCode);
    _$hash = $jc(_$hash, missedQueries.hashCode);
    _$hash = $jc(_$hash, chatQuestions.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelierPassport')
          ..add('readiness', readiness)
          ..add('missedQueries', missedQueries)
          ..add('chatQuestions', chatQuestions))
        .toString();
  }
}

class HotelierPassportBuilder
    implements Builder<HotelierPassport, HotelierPassportBuilder> {
  _$HotelierPassport? _$v;

  HotelierPassportReadinessBuilder? _readiness;
  HotelierPassportReadinessBuilder get readiness =>
      _$this._readiness ??= HotelierPassportReadinessBuilder();
  set readiness(HotelierPassportReadinessBuilder? readiness) =>
      _$this._readiness = readiness;

  ListBuilder<MissedQuery>? _missedQueries;
  ListBuilder<MissedQuery> get missedQueries =>
      _$this._missedQueries ??= ListBuilder<MissedQuery>();
  set missedQueries(ListBuilder<MissedQuery>? missedQueries) =>
      _$this._missedQueries = missedQueries;

  ListBuilder<ChatQuestion>? _chatQuestions;
  ListBuilder<ChatQuestion> get chatQuestions =>
      _$this._chatQuestions ??= ListBuilder<ChatQuestion>();
  set chatQuestions(ListBuilder<ChatQuestion>? chatQuestions) =>
      _$this._chatQuestions = chatQuestions;

  HotelierPassportBuilder() {
    HotelierPassport._defaults(this);
  }

  HotelierPassportBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _readiness = $v.readiness.toBuilder();
      _missedQueries = $v.missedQueries.toBuilder();
      _chatQuestions = $v.chatQuestions.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelierPassport other) {
    _$v = other as _$HotelierPassport;
  }

  @override
  void update(void Function(HotelierPassportBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelierPassport build() => _build();

  _$HotelierPassport _build() {
    _$HotelierPassport _$result;
    try {
      _$result = _$v ??
          _$HotelierPassport._(
            readiness: readiness.build(),
            missedQueries: missedQueries.build(),
            chatQuestions: chatQuestions.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'readiness';
        readiness.build();
        _$failedField = 'missedQueries';
        missedQueries.build();
        _$failedField = 'chatQuestions';
        chatQuestions.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelierPassport', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
