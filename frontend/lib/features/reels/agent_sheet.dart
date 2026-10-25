import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/search/result_card.dart' show firstSentence;
import 'package:odin_app/widgets/status_mark.dart';

/// Окно «агента по отелю»: мини-чат, где на вопрос отвечает агент, зная контекст —
/// совпадения по запросу из рилса и признаки из карточки отеля.
/// ponytail: эндпоинта чата в контракте нет — ответы детерминированные по данным;
/// upgrade: chat-API в odin_api и LLM-контекст отеля.
Future<void> showAgentSheet(BuildContext context, Reel reel) {
  final wide = MediaQuery.sizeOf(context).width >= 1024;
  if (wide) {
    return showDialog<void>(
      context: context,
      builder: (_) => Dialog(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 480, maxHeight: 620),
          child: AgentChat(reel: reel),
        ),
      ),
    );
  }
  return showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    builder: (_) => ConstrainedBox(
      constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * .85),
      child: SizedBox(height: 620, child: AgentChat(reel: reel)),
    ),
  );
}

class AgentChat extends ConsumerStatefulWidget {
  const AgentChat({required this.reel, super.key});

  final Reel reel;

  @override
  ConsumerState<AgentChat> createState() => _AgentChatState();
}

class _AgentChatState extends ConsumerState<AgentChat> {
  final _input = TextEditingController();
  final _answers = <({String question, List<_Fact> facts})>[];

  @override
  void dispose() {
    _input.dispose();
    super.dispose();
  }

  /// Всё, что агент знает об отеле: сначала совпадения по запросу, остальное — из карточки.
  List<_Fact> get _facts {
    final out = <String, _Fact>{};
    for (final m in widget.reel.matches) {
      out[m.featureCode] = _Fact(
        m.title,
        m.featureCode,
        m.value,
        m.unit,
        m.unitLabel,
        MatchStatus.parse(m.status.name),
      );
    }
    final detail = ref.watch(hotelProvider(widget.reel.hotel.id)).value;
    if (detail != null) {
      for (final f in detail.features) {
        out.putIfAbsent(
          f.featureCode,
          () => _Fact(f.title, f.featureCode, f.value, f.valueUnit, f.unitLabel, _status(f.status)),
        );
      }
    }
    return out.values.toList();
  }

  /// Подсказки-вопросы: короткие известные признаки отеля.
  List<String> get _chips =>
      _facts.where((f) => f.status != MatchStatus.unknown && f.title.length <= 24).map((f) => f.title).take(4).toList();

  void _ask(String q) {
    final text = q.trim();
    if (text.isEmpty) return;
    final tokens = _tokens(text);
    final facts = _facts
        .where((f) => tokens.any((t) => _hits(t, '${f.title} ${f.code.replaceAll('_', ' ')}')))
        .toList();
    setState(() {
      _answers.add((question: text, facts: facts));
      _input.clear();
    });
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      _header(context),
      Expanded(child: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 8), children: _messages(context))),
      _askBar(),
    ],
  );

  Widget _header(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(20, 16, 20, 8),
    child: Row(
      children: [
        const Icon(Icons.auto_awesome_rounded, color: Palette.blue),
        const SizedBox(width: 10),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Агент по отелю', style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              Text(widget.reel.hotel.name, maxLines: 1, overflow: TextOverflow.ellipsis, style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3)),
            ],
          ),
        ),
      ],
    ),
  );

  List<Widget> _messages(BuildContext context) => [
    Text(
      'Контекст ленты: ${firstSentence(widget.reel.explanation.text)}',
      style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
    ),
    for (final a in _answers) ...[
      Align(
        alignment: Alignment.centerRight,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
          decoration: const BoxDecoration(color: Palette.blueTint, borderRadius: Radii.m),
          child: Text(a.question, style: Theme.of(context).textTheme.bodyMedium?.copyWith(fontWeight: FontWeight.w600)),
        ),
      ),
      if (a.facts.isEmpty)
        Padding(
          padding: const EdgeInsets.only(top: 8),
          child: Text(
            'Такого про отель пока не знаю. Спросите про: ${_chips.take(3).join(', ')}',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
          ),
        )
      else
        for (final f in a.facts) _FactRow(fact: f),
    ],
  ];

  Widget _askBar() => Padding(
    padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          spacing: 8,
          children: [for (final c in _chips) ActionChip(label: Text(c), onPressed: () => _ask(c))],
        ),
        const SizedBox(height: 8),
        TextField(
          controller: _input,
          onSubmitted: _ask,
          textInputAction: TextInputAction.send,
          decoration: InputDecoration(
            hintText: 'Спросите про отель — вид, тишину, пляж…',
            suffixIcon: IconButton(
              icon: const Icon(Icons.send_rounded),
              tooltip: 'Спросить',
              onPressed: () => _ask(_input.text),
            ),
          ),
        ),
      ],
    ),
  );
}

/// Статус признака из карточки в статус поиска: measured → совпадение по виду.
MatchStatus _status(FeatureValueStatusEnum s) => switch (s.name) {
  'known' => MatchStatus.match,
  'conflict' => MatchStatus.conflict,
  _ => MatchStatus.unknown,
};

/// Вопрос → значимые слова; короткие и служебные («есть ли», «про») выкидываем.
List<String> _tokens(String q) =>
    q.toLowerCase().replaceAll('ё', 'е').split(RegExp('[^a-zа-я0-9]+')).where((t) => t.length >= 3 && !_stop.contains(t)).toList();

const _stop = {'есть', 'нет', 'про', 'отель', 'отеле', 'отеля', 'какой', 'какая', 'какие', 'сколько', 'где', 'как', 'можно', 'будет', 'или', 'чем', 'что', 'нужно', 'хочу', 'нужен', 'хорошо', 'правда'};

/// Слово вопроса против слов названия: «тихо» ловит «тихий», «бассейна» — «бассейн».
bool _hits(String token, String haystack) =>
    haystack.toLowerCase().replaceAll('ё', 'е').split(RegExp('[^a-zа-я0-9]+')).any((w) => w.length >= 3 && (w.startsWith(token) || token.startsWith(w)));

class _Fact {
  const _Fact(this.title, this.code, this.value, this.unit, this.where, this.status);

  final String title;
  final String code;
  final Object? value;
  final String? unit;

  /// Где измерено: «западный фасад, с 5-го этажа».
  final String? where;
  final MatchStatus status;
}

class _FactRow extends StatelessWidget {
  const _FactRow({required this.fact});

  final _Fact fact;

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
              Text(formatValue(fact.value, unit: fact.unit, code: fact.code), style: Theme.of(context).textTheme.bodyLarge?.copyWith(fontWeight: FontWeight.w600)),
              if (fact.where != null)
                Text(fact.where!, style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3)),
            ],
          ),
        ),
      ],
    ),
  );
}
