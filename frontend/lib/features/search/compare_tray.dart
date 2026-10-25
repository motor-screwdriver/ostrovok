import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Тёмная плавающая панель выбранных для сравнения (внизу списка).
/// С `autoHide` сама исчезает через заданное время — для ленты рилсов, где панель
/// перекрывает подпись; выбор при этом сохраняется и панель вернётся при новом добавлении.
class CompareTray extends ConsumerStatefulWidget {
  const CompareTray({this.autoHide, super.key});

  final Duration? autoHide;

  @override
  ConsumerState<CompareTray> createState() => _CompareTrayState();
}

class _CompareTrayState extends ConsumerState<CompareTray> {
  Timer? _hide;
  var _hidden = false;

  @override
  void dispose() {
    _hide?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final ids = ref.watch(compareSelectionProvider);
    // любое изменение выбора в режиме autoHide: показать и перезапустить таймер
    ref.listen(compareSelectionProvider, (_, next) {
      _hide?.cancel();
      if (next.isEmpty || widget.autoHide == null) return;
      setState(() => _hidden = false);
      _hide = Timer(widget.autoHide!, () {
        if (mounted) setState(() => _hidden = true);
      });
    });
    if (ids.isEmpty || _hidden) return const SizedBox.shrink();
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      padding: const EdgeInsets.fromLTRB(16, 8, 8, 8),
      decoration: const BoxDecoration(color: Palette.ink, borderRadius: Radii.m),
      child: Row(
        children: [
          Expanded(
            child: Text(
              'К сравнению: ${ids.length}',
              style: sans(weight: FontWeight.w500, color: Colors.white),
            ),
          ),
          TextButton(
            onPressed: () => ref.read(compareSelectionProvider.notifier).clear(),
            style: TextButton.styleFrom(foregroundColor: Colors.white),
            child: const Text('Сбросить'),
          ),
          const SizedBox(width: 4),
          FilledButton(
            onPressed: ids.length < 2 ? null : () => context.go('/compare?ids=${ids.join(',')}'),
            child: const Text('Сравнить'),
          ),
        ],
      ),
    );
  }
}
