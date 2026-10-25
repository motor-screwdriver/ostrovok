import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Статус признака из карточки в статус поиска: measured → совпадение по виду.
MatchStatus factStatus(FeatureValueStatusEnum s) => switch (s.name) {
  'known' => MatchStatus.match,
  'conflict' => MatchStatus.conflict,
  _ => MatchStatus.unknown,
};

/// Вопрос → значимые слова; короткие и служебные («есть ли», «про») выкидываем.
List<String> questionTokens(String q) => q
    .toLowerCase()
    .replaceAll('ё', 'е')
    .split(RegExp('[^a-zа-я0-9]+'))
    .where((t) => t.length >= 3 && !_stopWords.contains(t))
    .toList();

const _stopWords = {
  'есть',
  'нет',
  'про',
  'отель',
  'отеле',
  'отеля',
  'какой',
  'какая',
  'какие',
  'сколько',
  'где',
  'как',
  'можно',
  'будет',
  'или',
  'чем',
  'что',
  'нужно',
  'хочу',
  'нужен',
  'хорошо',
  'правда',
};

/// Слово вопроса против слов названия: «тихо» ловит «тихий», «бассейна» — «бассейн».
bool tokenHits(String token, String haystack) => haystack
    .toLowerCase()
    .replaceAll('ё', 'е')
    .split(RegExp('[^a-zа-я0-9]+'))
    .any((w) => w.length >= 3 && (w.startsWith(token) || token.startsWith(w)));

class AgentFact {
  const AgentFact(this.title, this.code, this.value, this.unit, this.where, this.status);

  final String title;
  final String code;
  final Object? value;
  final String? unit;

  /// Где измерено: «западный фасад, с 5-го этажа».
  final String? where;
  final MatchStatus status;
}

class AgentFactRow extends StatelessWidget {
  const AgentFactRow({required this.fact, super.key});

  final AgentFact fact;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 10),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        StatusMark(fact.status, size: 22),
        const SizedBox(width: 10),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(fact.title, style: Theme.of(context).textTheme.titleSmall),
              Text(
                formatValue(fact.value, unit: fact.unit, code: fact.code),
                style: Theme.of(context).textTheme.bodyLarge?.copyWith(fontWeight: FontWeight.w600),
              ),
              if (fact.where != null)
                Text(
                  fact.where!,
                  style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
                ),
            ],
          ),
        ),
      ],
    ),
  );
}
