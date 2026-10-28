/// Вкладка «Паспорт»: готовность данных отеля и упущенные запросы гостей.
/// Отельер видит, за что платит вниманием: что уже известно и что гости искали, а данных нет.
library;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

class PassportTab extends ConsumerWidget {
  const PassportTab({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(passportProvider(hotelId))
      .when(
        skipLoadingOnReload: true,
        loading: () => const Skeleton(lines: 4, label: 'Загружаем паспорт'),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(passportProvider(hotelId))),
        data: (p) => ListView(
          padding: const EdgeInsets.all(16),
          children: [
            _Readiness(readiness: p.readiness),
            const SizedBox(height: 12),
            _Missed(missed: p.missedQueries.toList()),
            if (p.chatQuestions.isNotEmpty) ...[
              const SizedBox(height: 12),
              _Chat(questions: p.chatQuestions.toList()),
            ],
          ],
        ),
      );
}

class _Readiness extends StatelessWidget {
  const _Readiness({required this.readiness});

  final HotelierPassportReadiness readiness;

  @override
  Widget build(BuildContext context) {
    final known = readiness.known;
    final total = readiness.total == 0 ? 1 : readiness.total;
    return Panel(
      title: 'Готовность данных',
      icon: Icons.fact_check_outlined,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(
                child: ClipRRect(
                  borderRadius: Radii.s,
                  child: LinearProgressIndicator(
                    value: known / total,
                    minHeight: 8,
                    backgroundColor: Palette.line,
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Text('${known * 100 ~/ total} %', style: numeric(size: 18, weight: FontWeight.w700)),
            ],
          ),
          const SizedBox(height: 8),
          Text(
            'Известно $known из ${readiness.total} признаков каталога. '
            'Чем полнее паспорт, тем чаще отель находит гостей.',
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ],
      ),
    );
  }
}

class _Missed extends StatelessWidget {
  const _Missed({required this.missed});

  final List<MissedQuery> missed;

  @override
  Widget build(BuildContext context) {
    if (missed.isEmpty) {
      return const EmptyView(
        icon: Icons.check_circle_outline_rounded,
        title: 'Упущенных запросов нет',
        text: 'Гости находили у вас всё, что искали',
      );
    }
    return Panel(
      title: 'Упущенные запросы',
      icon: Icons.travel_explore_rounded,
      child: Column(
        children: [
          for (final (i, m) in missed.indexed) ...[
            if (i > 0) const Divider(height: 1),
            _MissedRow(m: m),
          ],
        ],
      ),
    );
  }
}

/// Вопросы из чата «агента по отелю», на которые не нашлось фактов: готовая тема для карточки.
class _Chat extends StatelessWidget {
  const _Chat({required this.questions});

  final List<ChatQuestion> questions;

  @override
  Widget build(BuildContext context) => Panel(
    title: 'Спрашивают в чате',
    icon: Icons.forum_outlined,
    child: Column(
      children: [
        for (final (i, q) in questions.indexed) ...[
          if (i > 0) const Divider(height: 1),
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 10),
            child: Row(
              children: [
                Expanded(child: Text('«${q.question}»', style: sans(size: 15))),
                const SizedBox(width: 8),
                Text(
                  '${plural(q.timesAsked, ('раз', 'раза', 'раз'))} · ${formatDate(q.lastAt)}',
                  style: sans(size: 13, color: Palette.ink2),
                ),
              ],
            ),
          ),
        ],
      ],
    ),
  );
}

class _MissedRow extends ConsumerWidget {
  const _MissedRow({required this.m});

  final MissedQuery m;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    void go(int tab) => ref.read(cabinetTabProvider.notifier).tab = tab;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(m.title, style: sans(size: 15, weight: FontWeight.w600)),
              ),
              Text(
                'спрашивали ${plural(m.timesAsked, ('раз', 'раза', 'раз'))}',
                style: sans(size: 13, color: Palette.ink2),
              ),
            ],
          ),
          const SizedBox(height: 2),
          Text(
            '«${m.lastQuery}» · ${formatDate(m.lastAt)}',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 8),
          // Строка не просто рассказывает об упущенном — ведёт закрыть пробел.
          _actions(go),
        ],
      ),
    );
  }

  Widget _actions(void Function(int tab) go) => Wrap(
    spacing: 4,
    children: [
      TextButton.icon(
        onPressed: () => go(0),
        icon: const Icon(Icons.reply_rounded, size: 18),
        label: const Text('Ответить гостям'),
      ),
      TextButton.icon(
        onPressed: () => go(2),
        icon: const Icon(Icons.add_rounded, size: 18),
        label: const Text('Добавить факт'),
      ),
    ],
  );
}
