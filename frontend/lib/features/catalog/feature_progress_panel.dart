import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Ход расчёта нового признака: заголовок со статусом, прогресс, покрытие тремя числами.
class FeatureProgressPanel extends ConsumerWidget {
  const FeatureProgressPanel({required this.requestId, super.key});

  final String requestId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(featureProgressProvider(requestId))
      .when(
        loading: () => const Skeleton(lines: 1, label: 'Загружаем ход расчёта'),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(featureProgressProvider(requestId))),
        data: (p) => _Body(progress: p),
      );
}

class _Body extends ConsumerWidget {
  const _Body({required this.progress});

  final FeatureProgress progress;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final p = progress;
    final rejected =
        p.status == FeatureProgressStatusEnum.rejected ||
        p.status == FeatureProgressStatusEnum.failed;
    final code = p.spec?.code ?? p.featureCode;
    final info = ref
        .watch(catalogProvider)
        .asData
        ?.value
        .where((f) => f.spec.code == code)
        .firstOrNull;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _title(context, p),
          if (rejected && p.reason != null) ...[
            const SizedBox(height: 8),
            Text(p.reason!, style: Theme.of(context).textTheme.bodyMedium),
          ],
          if (!rejected) ...[
            const SizedBox(height: 16),
            _progress(context, p),
            const SizedBox(height: 16),
            _Coverage(info: info, share: p.coverage),
          ],
        ],
      ),
    );
  }

  Widget _title(BuildContext context, FeatureProgress p) {
    final group = p.spec == null ? null : snake(p.spec!.group.name);
    return Row(
      children: [
        Icon(
          featureIcon(p.spec?.code ?? p.featureCode ?? '', group: group),
          size: 22,
          color: Palette.blue,
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            p.spec?.titleRu ?? 'Новое условие',
            style: Theme.of(context).textTheme.titleMedium,
          ),
        ),
        _status(p.status),
      ],
    );
  }

  Widget _progress(BuildContext context, FeatureProgress p) {
    final value = p.total == 0 ? 0.0 : p.done / p.total;
    return Semantics(
      liveRegion: true,
      label: '${p.done} из ${p.total} отелей',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ClipRRect(
            borderRadius: Radii.s,
            child: LinearProgressIndicator(value: value, minHeight: 8),
          ),
          const SizedBox(height: 6),
          Text('${p.done} из ${p.total} отелей', style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    );
  }

  Widget _status(FeatureProgressStatusEnum s) => switch (s) {
    FeatureProgressStatusEnum.ready => const MiniChip(
      icon: Icons.check_rounded,
      text: 'готово',
      ink: Palette.greenInk,
      background: Palette.greenTint,
    ),
    FeatureProgressStatusEnum.failed => const MiniChip(
      icon: Icons.error_outline_rounded,
      text: 'ошибка генерации',
      ink: Palette.red,
      background: Palette.redTint,
    ),
    FeatureProgressStatusEnum.rejected => const MiniChip(
      icon: Icons.close_rounded,
      text: 'отклонено',
      ink: Palette.red,
      background: Palette.redTint,
    ),
    _ => const MiniChip(
      icon: Icons.hourglass_top_rounded,
      text: 'считаем',
      ink: Palette.blue,
      background: Palette.blueTint,
    ),
  };
}

class _Coverage extends StatelessWidget {
  const _Coverage({required this.info, required this.share});

  final FeatureInfo? info;
  final num? share;

  @override
  Widget build(BuildContext context) {
    final c = info?.coverage;
    if (c == null) {
      if (share == null) return const SizedBox.shrink();
      return _Stat(
        Icons.check_circle_rounded,
        Palette.greenInk,
        confidencePercent(share!),
        'известно',
      );
    }
    return Wrap(
      spacing: 24,
      runSpacing: 8,
      children: [
        _Stat(Icons.check_circle_rounded, Palette.greenInk, '${c.known}', 'известно'),
        _Stat(Icons.question_mark_rounded, Palette.ink2, '${c.unknown}', 'неизвестно'),
        _Stat(Icons.priority_high_rounded, Palette.amber, '${c.conflict}', 'расходятся'),
      ],
    );
  }
}

class _Stat extends StatelessWidget {
  const _Stat(this.icon, this.ink, this.value, this.tooltip);

  final IconData icon;
  final Color ink;
  final String value;
  final String tooltip;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: tooltip,
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 20, color: ink),
        const SizedBox(width: 6),
        Text(value, style: numeric(size: 17, weight: FontWeight.w700)),
      ],
    ),
  );
}
