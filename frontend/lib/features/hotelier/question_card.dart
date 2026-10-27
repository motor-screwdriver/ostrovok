import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/hotelier/answer_form.dart';
import 'package:odin_app/features/hotelier/demand_badge.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/features/hotelier/parsed_view.dart';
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

/// Вопрос агента: поле ответа, затем реплика отельера и разобранные поля.
/// [flat] — внутри группы: без своей подложки, заголовок — только подпись юнита.
class QuestionCard extends ConsumerStatefulWidget {
  const QuestionCard({required this.question, super.key, this.flat = false});

  final HotelierQuestion question;
  final bool flat;

  @override
  ConsumerState<QuestionCard> createState() => _QuestionCardState();
}

class _QuestionCardState extends ConsumerState<QuestionCard> {
  final _controller = TextEditingController();
  var _sent = '';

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
        _title(context, q),
        const SizedBox(height: 12),
        Text(q.question, style: Theme.of(context).textTheme.bodyLarge),
        const SizedBox(height: 12),
        _body(q, flow),
      ],
    );
    return widget.flat
        ? Padding(padding: const EdgeInsets.symmetric(vertical: 12), child: content)
        : Panel(child: content);
  }

  /// Название признака (вне группы) и подпись юнита; причина вопроса — иконкой с подсказкой.
  Widget _title(BuildContext context, HotelierQuestion q) {
    final reason = _reasons[q.reason];
    final unit = questionUnitLabel(q);
    final style = Theme.of(context).textTheme.titleSmall;
    return Row(
      children: [
        Icon(
          widget.flat ? Icons.explore_rounded : featureIcon(q.featureCode),
          size: 20,
          color: Palette.blue,
        ),
        const SizedBox(width: 8),
        Expanded(
          child: widget.flat && unit != null
              ? Text(unit, style: style)
              : Text.rich(
                  TextSpan(
                    text: q.featureTitle ?? q.featureCode,
                    children: [if (unit != null) TextSpan(text: ' · $unit')],
                  ),
                  style: style,
                ),
        ),
        if ((q.demand ?? 0) > 0) ...[DemandBadge(demand: q.demand), const SizedBox(width: 8)],
        if (reason != null)
          Tooltip(
            message: reason.$2,
            child: Icon(reason.$1, size: 20, color: Palette.ink3, semanticLabel: reason.$2),
          ),
      ],
    );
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
          _input(),
        ],
      );
    }
    final text = q.answerText ?? _sent;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        _Bubble(text: answerDisplay(text)),
        const SizedBox(height: 8),
        if (busy) const _Parsing() else ParsedView(question: q),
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
        textInputAction: TextInputAction.send,
        onSubmitted: (_) => _submit(),
        decoration: InputDecoration(
          hintText: 'Ответьте своими словами',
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

class _Bubble extends StatelessWidget {
  const _Bubble({required this.text});

  final String text;

  @override
  Widget build(BuildContext context) => ConstrainedBox(
    constraints: const BoxConstraints(maxWidth: 520),
    child: DecoratedBox(
      decoration: const BoxDecoration(color: Palette.blueTint, borderRadius: Radii.m),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        child: Text(text, style: sans()),
      ),
    ),
  );
}

class _Parsing extends StatelessWidget {
  const _Parsing();

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    label: 'Разбираем ответ',
    child: SizedBox(
      width: 200,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const ClipRRect(borderRadius: Radii.s, child: LinearProgressIndicator(minHeight: 4)),
          const SizedBox(height: 6),
          Text('Разбираем ответ', style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    ),
  );
}
