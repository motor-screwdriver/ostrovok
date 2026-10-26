import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/reels/agent_facts.dart';
import 'package:odin_app/features/reels/agent_providers.dart';

/// Окно «агента по отелю»: мини-чат, где на вопрос отвечает серверный агент с контекстом
/// отеля — совпадения по запросу из рилса и признаки из карточки. Без LLM сервер отвечает
/// по сохранённым данным (generated_by = fallback), интерфейс честно это подписывает.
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
  final _scroll = ScrollController();

  @override
  void dispose() {
    _input.dispose();
    _scroll.dispose();
    super.dispose();
  }

  String get _hotelId => widget.reel.hotel.id;

  /// Подсказки-вопросы: короткие известные признаки отеля из карточки.
  List<String> get _chips => _knownFeatures()
      .where((f) => f.value != null && f.title.length <= 24)
      .map((f) => f.title)
      .take(4)
      .toList();

  List<FeatureValueView> _knownFeatures() {
    final detail = ref.watch(hotelProvider(_hotelId)).value;
    return detail?.features.toList() ?? const <FeatureValueView>[];
  }

  Future<void> _ask(String q) async {
    final text = q.trim();
    if (text.isEmpty) return;
    _input.clear();
    await ref.read(agentChatProvider(_hotelId).notifier).ask(text);
    if (_scroll.hasClients) {
      await _scroll.animateTo(
        _scroll.position.maxScrollExtent,
        duration: const Duration(milliseconds: 250),
        curve: Curves.easeOut,
      );
    }
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      _header(context),
      Expanded(child: _messages()),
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
              Text(
                'Агент по отелю',
                style: Theme.of(
                  context,
                ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700),
              ),
              Text(
                widget.reel.hotel.name,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
              ),
            ],
          ),
        ),
      ],
    ),
  );

  Widget _messages() => Consumer(
    builder: (context, ref, _) {
      final chat = ref.watch(agentChatProvider(_hotelId));
      return ListView(
        controller: _scroll,
        padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
        children: [
          Text(
            'Контекст ленты: ${firstSentence(widget.reel.explanation.text)}',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
          ),
          for (final t in chat.turns) ..._turn(context, t),
          if (chat.loading)
            const Padding(
              padding: EdgeInsets.only(top: 12),
              child: Center(
                child: SizedBox(
                  width: 20,
                  height: 20,
                  child: CircularProgressIndicator(strokeWidth: 2),
                ),
              ),
            ),
          if (chat.error != null)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(
                chat.error!,
                style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.red),
              ),
            ),
        ],
      );
    },
  );

  List<Widget> _turn(BuildContext context, AgentTurn t) => [
    Align(
      alignment: Alignment.centerRight,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: const BoxDecoration(color: Palette.blueTint, borderRadius: Radii.m),
        child: Text(
          t.question,
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(fontWeight: FontWeight.w600),
        ),
      ),
    ),
    Padding(
      padding: const EdgeInsets.only(top: 8),
      child: Text(t.answer, style: Theme.of(context).textTheme.bodyLarge),
    ),
    if (t.generatedBy == HotelAskResponseGeneratedByEnum.fallback)
      Padding(
        padding: const EdgeInsets.only(top: 2),
        child: Text(
          'Ответ по сохранённым данным, без языковой модели',
          style: Theme.of(context).textTheme.bodySmall?.copyWith(color: Palette.ink3),
        ),
      ),
    for (final f in t.facts)
      AgentFactRow(
        fact: AgentFact(
          f.title,
          f.featureCode,
          f.value,
          f.valueUnit,
          f.unitLabel,
          factStatus(f.status.name),
        ),
      ),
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
