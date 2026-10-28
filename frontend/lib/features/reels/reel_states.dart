import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/search/example_chips.dart';
import 'package:odin_app/features/search/results_header.dart' show queryUnderstood;
import 'package:odin_app/widgets/states.dart';

/// Состояние ленты без рилсов: нет запроса, не поняли, пусто, только «требуют проверки».
/// null — рилсы есть, показываем ленту.
Widget? reelsEmptyState(BuildContext context, ReelsResponse? reels, ValueChanged<String> onPick) {
  if (reels == null) {
    return const EmptyView(
      icon: Icons.travel_explore_rounded,
      title: 'Что важно в отеле?',
      text: 'Опишите отель в поиске — и листайте ответы лентой',
    );
  }
  if (!queryUnderstood(reels.parsed)) {
    return EmptyView(
      icon: Icons.help_outline_rounded,
      title: 'Не поняли запрос',
      text: 'Назовите вид, тишину, пляж или добавьте своё условие',
      action: ExampleChips(onPick: onPick),
    );
  }
  if (reels.results.isNotEmpty) return null;
  if (reels.needsVerification?.isEmpty ?? true) {
    return const EmptyView(title: 'Ничего не нашлось', text: 'Уберите одно из условий');
  }
  // Совпадений нет, но API подобрал кандидатов «требуют проверки» — как в списке,
  // не оставляем ленту мёртвым концом.
  return EmptyView(
    title: 'Требуют проверки: ${reels.needsVerification!.length}',
    text: 'Совпадений пока нет, но эти отели могут подойти',
    action: FilledButton.tonal(
      onPressed: () => context.go('/?q=${Uri.encodeComponent(reels.query)}'),
      child: const Text('Открыть списком'),
    ),
  );
}
