import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/widgets/panel.dart';

/// Компактная строка для частей запроса, которых нет в каталоге: предложение добавить признак
/// (proposed — поиск сам ничего не создаёт) или ход его расчёта.
class PendingBanner extends ConsumerWidget {
  const PendingBanner({required this.pending, required this.onReady, super.key});

  final PendingFeature pending;
  final VoidCallback onReady;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final id = pending.requestId;
    final progress = id == null ? null : ref.watch(featureProgressProvider(id)).asData?.value;
    final ready = progress?.status == FeatureProgressStatusEnum.ready;
    final rejected =
        pending.status == PendingFeatureStatusEnum.rejected ||
        progress?.status == FeatureProgressStatusEnum.rejected;
    final proposed = id == null && pending.status == PendingFeatureStatusEnum.proposed;
    final title = proposed
        ? '«${pending.text}» пока не умеем искать'
        : _title(rejected: rejected, ready: ready);
    final reason = progress?.reason ?? pending.message;
    final done = progress == null ? 0 : progress.done;
    final total = progress == null ? 0 : progress.total;
    return Panel(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      child: Row(
        children: [
          if (rejected)
            const Icon(Icons.block_rounded, color: Palette.red)
          else if (proposed)
            const Icon(Icons.help_outline_rounded, color: Palette.ink3)
          else
            _icon(Icons.ev_station_rounded),
          const SizedBox(width: 12),
          Expanded(
            child: Tooltip(
              message: rejected && reason != null ? reason : '«${pending.text}»',
              child: _status(context, title, done, total, show: progress != null && !rejected),
            ),
          ),
          if (proposed) _AddButton(text: pending.text) else ..._actions(context, id, ready: ready),
        ],
      ),
    );
  }

  static String _title({required bool rejected, required bool ready}) => rejected
      ? 'Условие не добавлено'
      : ready
      ? 'Новое условие готово'
      : 'Считаем новое условие';

  List<Widget> _actions(BuildContext context, String? id, {required bool ready}) => [
    if (ready)
      IconButton(
        tooltip: 'Обновить выдачу',
        onPressed: onReady,
        icon: _icon(Icons.refresh_rounded),
      ),
    if (id != null)
      IconButton(
        tooltip: 'Ход расчёта',
        onPressed: () => context.go('/features/new?request=$id'),
        icon: _icon(Icons.chevron_right_rounded),
      ),
  ];

  Widget _icon(IconData i) => Icon(i, color: Palette.blue);

  Widget _status(BuildContext context, String title, int done, int total, {required bool show}) {
    return Semantics(
      liveRegion: true,
      label: show ? '$title: $done из $total' : title,
      child: ExcludeSemantics(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(child: Text(title, style: Theme.of(context).textTheme.titleSmall)),
                if (show) Text('$done из $total', style: numeric(size: 13, color: Palette.ink2)),
              ],
            ),
            if (show) ...[
              const SizedBox(height: 6),
              ClipRRect(
                borderRadius: Radii.s,
                child: LinearProgressIndicator(
                  value: total == 0 ? null : done / total,
                  minHeight: 6,
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

/// Создать признак по непонятой фразе и перейти к ходу расчёта.
class _AddButton extends ConsumerWidget {
  const _AddButton({required this.text});

  final String text;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final busy = ref.watch(newFeatureFlowProvider)?.isLoading ?? false;
    return IconButton(
      tooltip: 'Добавить условие',
      onPressed: busy
          ? null
          : () async {
              final flow = ref.read(newFeatureFlowProvider.notifier);
              await flow.submit(text);
              final id = ref.read(newFeatureFlowProvider)?.asData?.value.requestId;
              if (id != null && context.mounted) context.go('/features/new?request=$id');
            },
      icon: const Icon(Icons.add_circle_outline_rounded, color: Palette.blue),
    );
  }
}
