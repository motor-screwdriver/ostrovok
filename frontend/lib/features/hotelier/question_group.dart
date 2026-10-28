import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/features/hotelier/question_card.dart';

/// Вопросы одного признака по разным юнитам (фасадам): один раскрываемый блок вместо N одинаковых карточек.
class QuestionGroup extends StatelessWidget {
  const QuestionGroup({required this.questions, super.key});

  final List<HotelierQuestion> questions;

  @override
  Widget build(BuildContext context) {
    final first = questions.first;
    final open = questions.where((q) => q.status == HotelierQuestionStatusEnum.open).length;
    // Порядок внутри группы — серверный (по спросу); в заголовке — наибольший спрос по юнитам.
    final demand = questions.fold<int>(0, (m, q) => (q.demand ?? 0) > m ? q.demand! : m);
    return DecoratedBox(
      decoration: const BoxDecoration(color: Palette.surface, borderRadius: Radii.m),
      child: ExpansionTile(
        tilePadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
        leading: CircleAvatar(
          radius: 18,
          backgroundColor: Palette.blueTint,
          child: Icon(featureIcon(first.featureCode), size: 20, color: Palette.blue),
        ),
        title: Text(
          first.featureTitle ?? first.featureCode,
          style: sans(size: 15, weight: FontWeight.w600),
        ),
        subtitle: Text(
          [
            if (open > 0) 'без ответа $open из ${questions.length}' else 'все отвечены',
            if (demand > 0) 'гости искали ${plural(demand, ('раз', 'раза', 'раз'))}',
          ].join(' · '),
          style: sans(size: 13, color: Palette.ink2),
        ),
        shape: const Border(),
        collapsedShape: const Border(),
        childrenPadding: const EdgeInsets.symmetric(horizontal: 16),
        children: [
          for (final (i, q) in questions.indexed) ...[
            if (i > 0) const Divider(height: 1, color: Palette.line),
            QuestionCard(key: ValueKey(q.id), question: q, flat: true),
          ],
        ],
      ),
    );
  }
}

/// Открытые сверху, отвеченные ниже; вопросы одного признака по нескольким юнитам — в группу.
List<Widget> questionWidgets(List<HotelierQuestion> list) {
  final sorted = [
    ...list.where((q) => q.status == HotelierQuestionStatusEnum.open),
    ...list.where((q) => q.status != HotelierQuestionStatusEnum.open),
  ];
  final byCode = <String, List<HotelierQuestion>>{};
  for (final q in sorted) {
    byCode.putIfAbsent(q.featureCode, () => []).add(q);
  }
  final seen = <String>{};
  final out = <Widget>[];
  var first = true; // первый вопрос раскрыт: видно, как отвечать
  for (final q in sorted) {
    if (!seen.add(q.featureCode)) continue;
    final g = byCode[q.featureCode]!;
    final withUnit = g.where((x) => questionUnitLabel(x) != null).length;
    out
      ..add(
        g.length > 1 && withUnit == g.length
            ? QuestionGroup(questions: g)
            : QuestionCard(
                key: ValueKey(q.id),
                question: q,
                expanded: first && q.status == HotelierQuestionStatusEnum.open,
              ),
      )
      ..add(const SizedBox(height: 12));
    first = false;
  }
  return out;
}
