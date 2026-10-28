import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/hotelier/answer_form.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';
import 'package:odin_app/features/hotelier/parsed_view.dart';
import 'package:odin_app/features/hotelier/question_parts.dart';
import 'package:odin_app/widgets/panel.dart';

const _reasons = {
  HotelierQuestionReasonEnum.missing: (Icons.search_off_rounded, 'нет в открытых данных'),
  HotelierQuestionReasonEnum.lowConfidence: (Icons.network_check_rounded, 'низкая уверенность'),
  HotelierQuestionReasonEnum.conflict: (Icons.compare_arrows_rounded, 'расходятся источники'),
  HotelierQuestionReasonEnum.manual: (Icons.help_outline_rounded, 'уточняем'),
  HotelierQuestionReasonEnum.stale: (Icons.update_rounded, 'факт устарел'),
};

/// Подпись юнита: поле unit_label; у старых ответов API без него — из текста вопроса («…на сторону «…»?»).
String? questionUnitLabel(HotelierQuestion q) {
  if (q.unitId == null) return null;
  return q.unitLabel ?? RegExp('«([^»]+)»').firstMatch(q.question)?.group(1);
}

/// Вопрос агента карточкой-аккордеоном: в свёрнутом виде — что спрашиваем, сколько раз искали
/// и почему спрашиваем; раскрытый — быстрый ответ кнопками и поле «своими словами».
/// [flat] — внутри группы: без своей подложки, заголовок — только подпись юнита.
class QuestionCard extends ConsumerStatefulWidget {
  const QuestionCard({required this.question, super.key, this.flat = false, this.expanded = false});

  final HotelierQuestion question;
  final bool flat;

  /// Раскрыт сразу: так открыт первый вопрос — отельер видит, как отвечать, без лишнего клика.
  final bool expanded;

  @override
  ConsumerState<QuestionCard> createState() => _QuestionCardState();
}

class _QuestionCardState extends ConsumerState<QuestionCard> {
  final _controller = TextEditingController();
  var _sent = '';
  late var _open = widget.expanded || widget.flat;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _submit() {
    final text = _controller.text.trim();
    if (text.isEmpty) return;
    _send(text);
  }

  void _send(String text) {
    setState(() => _sent = text);
    unawaited(ref.read(answerFlowProvider(widget.question).notifier).submit(text));
  }

  @override
  Widget build(BuildContext context) {
    final flow = ref.watch(answerFlowProvider(widget.question));
    final q = flow?.asData?.value ?? widget.question;
    final content = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        InkWell(
          borderRadius: Radii.m,
          onTap: widget.flat ? null : () => setState(() => _open = !_open),
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 4),
            child: _title(context, q),
          ),
        ),
        AnimatedSize(
          duration: const Duration(milliseconds: 220),
          curve: Curves.easeOutQuart,
          alignment: Alignment.topCenter,
          child: _open ? _expanded(context, q, flow) : const SizedBox(width: double.infinity),
        ),
      ],
    );
    return widget.flat
        ? Padding(padding: const EdgeInsets.symmetric(vertical: 12), child: content)
        : Panel(child: content);
  }

  Widget _expanded(BuildContext context, HotelierQuestion q, AsyncValue<HotelierQuestion>? flow) =>
      Padding(
        padding: EdgeInsets.only(
          top: 12,
          left: widget.flat || MediaQuery.widthOf(context) < 600
              ? 0
              : 52, // на телефоне отступ съедает строку
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(q.question, style: sans(size: 16, height: 1.45)),
            const SizedBox(height: 16),
            _body(q, flow),
          ],
        ),
      );

  /// Иконка признака в круге, название и юнит; строкой ниже — спрос и причина; справа — статус.
  Widget _title(BuildContext context, HotelierQuestion q) {
    final unit = questionUnitLabel(q);
    final answered = q.status != HotelierQuestionStatusEnum.open;
    final title = widget.flat && unit != null
        ? unit
        : [q.featureTitle ?? q.featureCode, ?unit].join(' · ');
    return Row(
      children: [
        if (!widget.flat) ...[
          QuestionBadge(icon: featureIcon(q.featureCode), done: answered),
          const SizedBox(width: 16),
        ],
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: sans(size: 15, weight: FontWeight.w600)),
              const SizedBox(height: 2),
              Text(_why(q), style: sans(size: 13, color: Palette.ink2)),
            ],
          ),
        ),
        if (answered)
          const MiniChip(
            icon: Icons.check_rounded,
            text: 'ответ есть',
            ink: Palette.greenInk,
            background: Palette.greenTint,
          )
        else if (!widget.flat)
          AnimatedRotation(
            turns: _open ? .5 : 0,
            duration: const Duration(milliseconds: 220),
            child: const Icon(Icons.expand_more_rounded, color: Palette.ink3),
          ),
      ],
    );
  }

  /// «Гости искали 43 раза · нет в открытых данных»: зачем отвечать — первым.
  static String _why(HotelierQuestion q) {
    final demand = q.demand ?? 0;
    return [
      if (demand > 0) 'Гости искали ${plural(demand, ('раз', 'раза', 'раз'))}',
      ?_reasons[q.reason]?.$2,
    ].join(' · ');
  }

  Widget _body(HotelierQuestion q, AsyncValue<HotelierQuestion>? flow) {
    final busy = flow is AsyncLoading || q.status == HotelierQuestionStatusEnum.parsing;
    if (q.status == HotelierQuestionStatusEnum.open && !busy || flow is AsyncError) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (flow is AsyncError) ...[
            Text(userMessage(flow!.error!), style: sans(color: Palette.red)),
            const SizedBox(height: 8),
          ],
          HotelierAnswerForm(featureCode: q.featureCode, onSubmit: _send),
          const SizedBox(height: 12),
          _input(),
        ],
      );
    }
    final text = q.answerText ?? _sent;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        AnswerBubble(text: answerDisplay(text)),
        const SizedBox(height: 8),
        if (busy) const ParsingNote() else ParsedView(question: q),
      ],
    );
  }

  Widget _input() => Semantics(
    textField: true,
    label: 'Ваш ответ',
    child: ListenableBuilder(
      listenable: _controller,
      builder: (context, _) => TextField(
        controller: _controller,
        maxLength: 2000,
        minLines: 1,
        maxLines: 4,
        textInputAction: TextInputAction.send,
        onSubmitted: (_) => _submit(),
        decoration: InputDecoration(
          hintText: 'Или ответьте своими словами: агент разберёт',
          counterText: '',
          suffixIcon: IconButton(
            tooltip: 'Отправить',
            color: Palette.blue,
            icon: const Icon(Icons.send_rounded),
            onPressed: _controller.text.trim().isEmpty ? null : _submit,
          ),
        ),
      ),
    ),
  );
}
