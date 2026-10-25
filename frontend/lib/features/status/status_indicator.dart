import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/status/status_providers.dart';
import 'package:odin_app/widgets/status_mark.dart';

({MatchStatus mark, String text}) summarize(SystemStatus s) {
  final down = s.components.where((c) => c.status == SystemStatusComponentsInnerStatusEnum.down);
  final degraded = s.components.where(
    (c) => c.status == SystemStatusComponentsInnerStatusEnum.degraded,
  );
  if (down.isNotEmpty) return (mark: MatchStatus.mismatch, text: 'Недоступно: ${down.length}');
  if (degraded.isNotEmpty) return (mark: MatchStatus.unknown, text: 'Частично: ${degraded.length}');
  return (mark: MatchStatus.match, text: 'Источники в норме');
}

const _states = {'ok': 'работает', 'degraded': 'с перебоями', 'down': 'недоступен'};

/// Одна иконка состояния источников; подробности — в подсказке и по нажатию.
class StatusIndicator extends ConsumerWidget {
  const StatusIndicator({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final status = ref.watch(statusProvider);
    return status.when(
      loading: () => const SizedBox(width: 44, height: 44),
      error: (_, _) => _icon(context, null),
      data: (s) => _icon(context, s),
    );
  }

  Widget _icon(BuildContext context, SystemStatus? s) {
    final x = s == null ? null : summarize(s);
    final (icon, color) = switch (x?.mark) {
      MatchStatus.match => (Icons.cloud_done_rounded, Palette.greenInk),
      MatchStatus.mismatch => (Icons.cloud_off_rounded, Palette.red),
      // часть источников с перебоями — поиск работает, тревожный значок на первом экране только пугает
      MatchStatus.unknown => (Icons.cloud_queue_rounded, Palette.ink2),
      _ => (Icons.cloud_queue_rounded, Palette.ink2),
    };
    final lines = s == null
        ? 'Статус неизвестен'
        : [x!.text, for (final c in s.components) '${c.name}: ${_state(c.status)}'].join('\n');
    return IconButton(
      tooltip: lines,
      onPressed: () => showDialog<void>(
        context: context,
        builder: (_) => _StatusDialog(status: s),
      ),
      icon: Icon(icon, color: color, size: 24, semanticLabel: lines.split('\n').first),
    );
  }
}

String _state(SystemStatusComponentsInnerStatusEnum s) => _states[snake(s.name)] ?? '';

MatchStatus _mark(SystemStatusComponentsInnerStatusEnum s) => switch (s) {
  SystemStatusComponentsInnerStatusEnum.ok => MatchStatus.match,
  SystemStatusComponentsInnerStatusEnum.down => MatchStatus.mismatch,
  _ => MatchStatus.conflict,
};

class _StatusDialog extends StatelessWidget {
  const _StatusDialog({required this.status});

  final SystemStatus? status;

  @override
  Widget build(BuildContext context) {
    final s = status;
    return AlertDialog(
      backgroundColor: Palette.surface,
      shape: const RoundedRectangleBorder(borderRadius: Radii.m),
      title: const Text('Источники данных'),
      content: SizedBox(
        width: 380,
        child: s == null
            ? const Text('Статус неизвестен. Поиск может работать с ограничениями.')
            : ListView(shrinkWrap: true, children: [for (final c in s.components) _row(c)]),
      ),
      actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('Закрыть'))],
    );
  }

  Widget _row(SystemStatusComponentsInner c) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 6),
    child: Row(
      children: [
        StatusMark(_mark(c.status)),
        const SizedBox(width: 12),
        Expanded(child: Text(c.name, style: sans(size: 14))),
        Text(_state(c.status), style: sans(size: 13, color: Palette.ink2)),
      ],
    ),
  );
}
