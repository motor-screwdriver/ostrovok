import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Тёмная плавающая панель выбранных для сравнения (внизу списка и ленты).
class CompareTray extends ConsumerWidget {
  const CompareTray({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ids = ref.watch(compareSelectionProvider);
    if (ids.isEmpty) return const SizedBox.shrink();
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      padding: const EdgeInsets.fromLTRB(16, 8, 8, 8),
      decoration: const BoxDecoration(color: Palette.ink, borderRadius: Radii.m),
      child: Row(
        children: [
          const Icon(Icons.compare_arrows_rounded, color: Colors.white, size: 20),
          const SizedBox(width: 8),
          // Что выбрано и что делать дальше: с одним отелем сравнивать не с чем.
          Expanded(
            child: Text(
              ids.length < 2
                  ? 'Отель отмечен. Отметьте ещё один, чтобы сравнить'
                  : 'Отмечено ${ids.length} из ${CompareSelection.max}',
              style: sans(weight: FontWeight.w500, color: Colors.white),
            ),
          ),
          TextButton(
            onPressed: () => ref.read(compareSelectionProvider.notifier).clear(),
            style: TextButton.styleFrom(foregroundColor: Colors.white),
            child: const Text('Сбросить'),
          ),
          const SizedBox(width: 4),
          if (ids.length >= 2)
            FilledButton(
              onPressed: () => context.go('/compare?ids=${ids.join(',')}'),
              child: const Text('Сравнить'),
            ),
        ],
      ),
    );
  }
}
