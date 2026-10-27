// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'hotelier_question.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const HotelierQuestionReasonEnum _$hotelierQuestionReasonEnum_missing =
    const HotelierQuestionReasonEnum._('missing');
const HotelierQuestionReasonEnum _$hotelierQuestionReasonEnum_lowConfidence =
    const HotelierQuestionReasonEnum._('lowConfidence');
const HotelierQuestionReasonEnum _$hotelierQuestionReasonEnum_conflict =
    const HotelierQuestionReasonEnum._('conflict');
const HotelierQuestionReasonEnum _$hotelierQuestionReasonEnum_manual =
    const HotelierQuestionReasonEnum._('manual');
const HotelierQuestionReasonEnum _$hotelierQuestionReasonEnum_stale =
    const HotelierQuestionReasonEnum._('stale');

HotelierQuestionReasonEnum _$hotelierQuestionReasonEnumValueOf(String name) {
  switch (name) {
    case 'missing':
      return _$hotelierQuestionReasonEnum_missing;
    case 'lowConfidence':
      return _$hotelierQuestionReasonEnum_lowConfidence;
    case 'conflict':
      return _$hotelierQuestionReasonEnum_conflict;
    case 'manual':
      return _$hotelierQuestionReasonEnum_manual;
    case 'stale':
      return _$hotelierQuestionReasonEnum_stale;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HotelierQuestionReasonEnum> _$hotelierQuestionReasonEnumValues =
    BuiltSet<HotelierQuestionReasonEnum>(const <HotelierQuestionReasonEnum>[
  _$hotelierQuestionReasonEnum_missing,
  _$hotelierQuestionReasonEnum_lowConfidence,
  _$hotelierQuestionReasonEnum_conflict,
  _$hotelierQuestionReasonEnum_manual,
  _$hotelierQuestionReasonEnum_stale,
]);

const HotelierQuestionStatusEnum _$hotelierQuestionStatusEnum_open =
    const HotelierQuestionStatusEnum._('open');
const HotelierQuestionStatusEnum _$hotelierQuestionStatusEnum_parsing =
    const HotelierQuestionStatusEnum._('parsing');
const HotelierQuestionStatusEnum _$hotelierQuestionStatusEnum_answered =
    const HotelierQuestionStatusEnum._('answered');
const HotelierQuestionStatusEnum _$hotelierQuestionStatusEnum_closed =
    const HotelierQuestionStatusEnum._('closed');

HotelierQuestionStatusEnum _$hotelierQuestionStatusEnumValueOf(String name) {
  switch (name) {
    case 'open':
      return _$hotelierQuestionStatusEnum_open;
    case 'parsing':
      return _$hotelierQuestionStatusEnum_parsing;
    case 'answered':
      return _$hotelierQuestionStatusEnum_answered;
    case 'closed':
      return _$hotelierQuestionStatusEnum_closed;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HotelierQuestionStatusEnum> _$hotelierQuestionStatusEnumValues =
    BuiltSet<HotelierQuestionStatusEnum>(const <HotelierQuestionStatusEnum>[
  _$hotelierQuestionStatusEnum_open,
  _$hotelierQuestionStatusEnum_parsing,
  _$hotelierQuestionStatusEnum_answered,
  _$hotelierQuestionStatusEnum_closed,
]);

const HotelierQuestionAnsweredByEnum _$hotelierQuestionAnsweredByEnum_hotelier =
    const HotelierQuestionAnsweredByEnum._('hotelier');
const HotelierQuestionAnsweredByEnum
    _$hotelierQuestionAnsweredByEnum_simulator =
    const HotelierQuestionAnsweredByEnum._('simulator');

HotelierQuestionAnsweredByEnum _$hotelierQuestionAnsweredByEnumValueOf(
    String name) {
  switch (name) {
    case 'hotelier':
      return _$hotelierQuestionAnsweredByEnum_hotelier;
    case 'simulator':
      return _$hotelierQuestionAnsweredByEnum_simulator;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<HotelierQuestionAnsweredByEnum>
    _$hotelierQuestionAnsweredByEnumValues = BuiltSet<
        HotelierQuestionAnsweredByEnum>(const <HotelierQuestionAnsweredByEnum>[
  _$hotelierQuestionAnsweredByEnum_hotelier,
  _$hotelierQuestionAnsweredByEnum_simulator,
]);

Serializer<HotelierQuestionReasonEnum> _$hotelierQuestionReasonEnumSerializer =
    _$HotelierQuestionReasonEnumSerializer();
Serializer<HotelierQuestionStatusEnum> _$hotelierQuestionStatusEnumSerializer =
    _$HotelierQuestionStatusEnumSerializer();
Serializer<HotelierQuestionAnsweredByEnum>
    _$hotelierQuestionAnsweredByEnumSerializer =
    _$HotelierQuestionAnsweredByEnumSerializer();

class _$HotelierQuestionReasonEnumSerializer
    implements PrimitiveSerializer<HotelierQuestionReasonEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'missing': 'missing',
    'lowConfidence': 'low_confidence',
    'conflict': 'conflict',
    'manual': 'manual',
    'stale': 'stale',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'missing': 'missing',
    'low_confidence': 'lowConfidence',
    'conflict': 'conflict',
    'manual': 'manual',
    'stale': 'stale',
  };

  @override
  final Iterable<Type> types = const <Type>[HotelierQuestionReasonEnum];
  @override
  final String wireName = 'HotelierQuestionReasonEnum';

  @override
  Object serialize(Serializers serializers, HotelierQuestionReasonEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HotelierQuestionReasonEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HotelierQuestionReasonEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$HotelierQuestionStatusEnumSerializer
    implements PrimitiveSerializer<HotelierQuestionStatusEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'open': 'open',
    'parsing': 'parsing',
    'answered': 'answered',
    'closed': 'closed',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'open': 'open',
    'parsing': 'parsing',
    'answered': 'answered',
    'closed': 'closed',
  };

  @override
  final Iterable<Type> types = const <Type>[HotelierQuestionStatusEnum];
  @override
  final String wireName = 'HotelierQuestionStatusEnum';

  @override
  Object serialize(Serializers serializers, HotelierQuestionStatusEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HotelierQuestionStatusEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HotelierQuestionStatusEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$HotelierQuestionAnsweredByEnumSerializer
    implements PrimitiveSerializer<HotelierQuestionAnsweredByEnum> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'hotelier': 'hotelier',
    'simulator': 'simulator',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'hotelier': 'hotelier',
    'simulator': 'simulator',
  };

  @override
  final Iterable<Type> types = const <Type>[HotelierQuestionAnsweredByEnum];
  @override
  final String wireName = 'HotelierQuestionAnsweredByEnum';

  @override
  Object serialize(
          Serializers serializers, HotelierQuestionAnsweredByEnum object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  HotelierQuestionAnsweredByEnum deserialize(
          Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      HotelierQuestionAnsweredByEnum.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

class _$HotelierQuestion extends HotelierQuestion {
  @override
  final String id;
  @override
  final String hotelId;
  @override
  final String featureCode;
  @override
  final String? featureTitle;
  @override
  final String? unitId;
  @override
  final String? unitLabel;
  @override
  final HotelierQuestionReasonEnum reason;
  @override
  final int? demand;
  @override
  final String question;
  @override
  final BuiltMap<String, JsonObject?>? context;
  @override
  final HotelierQuestionStatusEnum status;
  @override
  final String? answerText;
  @override
  final BuiltMap<String, JsonObject?>? parsed;
  @override
  final HotelierQuestionAnsweredByEnum? answeredBy;
  @override
  final DateTime createdAt;
  @override
  final DateTime? answeredAt;

  factory _$HotelierQuestion(
          [void Function(HotelierQuestionBuilder)? updates]) =>
      (HotelierQuestionBuilder()..update(updates))._build();

  _$HotelierQuestion._(
      {required this.id,
      required this.hotelId,
      required this.featureCode,
      this.featureTitle,
      this.unitId,
      this.unitLabel,
      required this.reason,
      this.demand,
      required this.question,
      this.context,
      required this.status,
      this.answerText,
      this.parsed,
      this.answeredBy,
      required this.createdAt,
      this.answeredAt})
      : super._();
  @override
  HotelierQuestion rebuild(void Function(HotelierQuestionBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  HotelierQuestionBuilder toBuilder() =>
      HotelierQuestionBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is HotelierQuestion &&
        id == other.id &&
        hotelId == other.hotelId &&
        featureCode == other.featureCode &&
        featureTitle == other.featureTitle &&
        unitId == other.unitId &&
        unitLabel == other.unitLabel &&
        reason == other.reason &&
        demand == other.demand &&
        question == other.question &&
        context == other.context &&
        status == other.status &&
        answerText == other.answerText &&
        parsed == other.parsed &&
        answeredBy == other.answeredBy &&
        createdAt == other.createdAt &&
        answeredAt == other.answeredAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, hotelId.hashCode);
    _$hash = $jc(_$hash, featureCode.hashCode);
    _$hash = $jc(_$hash, featureTitle.hashCode);
    _$hash = $jc(_$hash, unitId.hashCode);
    _$hash = $jc(_$hash, unitLabel.hashCode);
    _$hash = $jc(_$hash, reason.hashCode);
    _$hash = $jc(_$hash, demand.hashCode);
    _$hash = $jc(_$hash, question.hashCode);
    _$hash = $jc(_$hash, context.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, answerText.hashCode);
    _$hash = $jc(_$hash, parsed.hashCode);
    _$hash = $jc(_$hash, answeredBy.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, answeredAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'HotelierQuestion')
          ..add('id', id)
          ..add('hotelId', hotelId)
          ..add('featureCode', featureCode)
          ..add('featureTitle', featureTitle)
          ..add('unitId', unitId)
          ..add('unitLabel', unitLabel)
          ..add('reason', reason)
          ..add('demand', demand)
          ..add('question', question)
          ..add('context', context)
          ..add('status', status)
          ..add('answerText', answerText)
          ..add('parsed', parsed)
          ..add('answeredBy', answeredBy)
          ..add('createdAt', createdAt)
          ..add('answeredAt', answeredAt))
        .toString();
  }
}

class HotelierQuestionBuilder
    implements Builder<HotelierQuestion, HotelierQuestionBuilder> {
  _$HotelierQuestion? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _hotelId;
  String? get hotelId => _$this._hotelId;
  set hotelId(String? hotelId) => _$this._hotelId = hotelId;

  String? _featureCode;
  String? get featureCode => _$this._featureCode;
  set featureCode(String? featureCode) => _$this._featureCode = featureCode;

  String? _featureTitle;
  String? get featureTitle => _$this._featureTitle;
  set featureTitle(String? featureTitle) => _$this._featureTitle = featureTitle;

  String? _unitId;
  String? get unitId => _$this._unitId;
  set unitId(String? unitId) => _$this._unitId = unitId;

  String? _unitLabel;
  String? get unitLabel => _$this._unitLabel;
  set unitLabel(String? unitLabel) => _$this._unitLabel = unitLabel;

  HotelierQuestionReasonEnum? _reason;
  HotelierQuestionReasonEnum? get reason => _$this._reason;
  set reason(HotelierQuestionReasonEnum? reason) => _$this._reason = reason;

  int? _demand;
  int? get demand => _$this._demand;
  set demand(int? demand) => _$this._demand = demand;

  String? _question;
  String? get question => _$this._question;
  set question(String? question) => _$this._question = question;

  MapBuilder<String, JsonObject?>? _context;
  MapBuilder<String, JsonObject?> get context =>
      _$this._context ??= MapBuilder<String, JsonObject?>();
  set context(MapBuilder<String, JsonObject?>? context) =>
      _$this._context = context;

  HotelierQuestionStatusEnum? _status;
  HotelierQuestionStatusEnum? get status => _$this._status;
  set status(HotelierQuestionStatusEnum? status) => _$this._status = status;

  String? _answerText;
  String? get answerText => _$this._answerText;
  set answerText(String? answerText) => _$this._answerText = answerText;

  MapBuilder<String, JsonObject?>? _parsed;
  MapBuilder<String, JsonObject?> get parsed =>
      _$this._parsed ??= MapBuilder<String, JsonObject?>();
  set parsed(MapBuilder<String, JsonObject?>? parsed) =>
      _$this._parsed = parsed;

  HotelierQuestionAnsweredByEnum? _answeredBy;
  HotelierQuestionAnsweredByEnum? get answeredBy => _$this._answeredBy;
  set answeredBy(HotelierQuestionAnsweredByEnum? answeredBy) =>
      _$this._answeredBy = answeredBy;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _answeredAt;
  DateTime? get answeredAt => _$this._answeredAt;
  set answeredAt(DateTime? answeredAt) => _$this._answeredAt = answeredAt;

  HotelierQuestionBuilder() {
    HotelierQuestion._defaults(this);
  }

  HotelierQuestionBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _hotelId = $v.hotelId;
      _featureCode = $v.featureCode;
      _featureTitle = $v.featureTitle;
      _unitId = $v.unitId;
      _unitLabel = $v.unitLabel;
      _reason = $v.reason;
      _demand = $v.demand;
      _question = $v.question;
      _context = $v.context?.toBuilder();
      _status = $v.status;
      _answerText = $v.answerText;
      _parsed = $v.parsed?.toBuilder();
      _answeredBy = $v.answeredBy;
      _createdAt = $v.createdAt;
      _answeredAt = $v.answeredAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(HotelierQuestion other) {
    _$v = other as _$HotelierQuestion;
  }

  @override
  void update(void Function(HotelierQuestionBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  HotelierQuestion build() => _build();

  _$HotelierQuestion _build() {
    _$HotelierQuestion _$result;
    try {
      _$result = _$v ??
          _$HotelierQuestion._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'HotelierQuestion', 'id'),
            hotelId: BuiltValueNullFieldError.checkNotNull(
                hotelId, r'HotelierQuestion', 'hotelId'),
            featureCode: BuiltValueNullFieldError.checkNotNull(
                featureCode, r'HotelierQuestion', 'featureCode'),
            featureTitle: featureTitle,
            unitId: unitId,
            unitLabel: unitLabel,
            reason: BuiltValueNullFieldError.checkNotNull(
                reason, r'HotelierQuestion', 'reason'),
            demand: demand,
            question: BuiltValueNullFieldError.checkNotNull(
                question, r'HotelierQuestion', 'question'),
            context: _context?.build(),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'HotelierQuestion', 'status'),
            answerText: answerText,
            parsed: _parsed?.build(),
            answeredBy: answeredBy,
            createdAt: BuiltValueNullFieldError.checkNotNull(
                createdAt, r'HotelierQuestion', 'createdAt'),
            answeredAt: answeredAt,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'context';
        _context?.build();

        _$failedField = 'parsed';
        _parsed?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'HotelierQuestion', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
