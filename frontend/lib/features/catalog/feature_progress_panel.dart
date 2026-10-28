import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Ход расчёта условия: пока считаем — шкала по отелям; готово — у скольких отелей ответ известен
/// и кнопка поиска. Шкала «20 из 20» для готового условия ничего не говорит: важно, сколько узнали.
class FeatureProgressPanel extends ConsumerWidget {
  const FeatureProgressPanel({required this.requestId, super.key});

  final String requestId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    // готово — покрытие в каталоге поменялось: перечитываем
    ref.listen(featureProgressProvider(requestId), (prev, next) {
      final ready = next.asData?.value.status == FeatureProgressStatusEnum.ready;
      if (ready && prev?.asData?.value.status != FeatureProgressStatusEnum.ready) {
        ref.invalidate(catalogProvider);
      }
    });
    return ref
        .watch(featureProgressProvider(requestId))
        .when(
          loading: () => const Skeleton(lines: 1, label: 'Загружаем ход расчёта'),
          error: (e, _) => ErrorView(
            error: e,
            onRetry: () => ref.invalidate(featureProgressProvider(requestId)),
          ),
          data: (p) => _Body(progress: p, existing: requestId.startsWith('existing-')),
        );
  }
}

class _Body extends ConsumerWidget {
  const _Body({required this.progress, required this.existing});

  final FeatureProgress progress;

  /// Условие уже было в каталоге: посчитано для всех отелей, шкала задач не нужна.
  final bool existing;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final p = progress;
    final code = p.spec?.code ?? p.featureCode;
    final coverage = ref
        .watch(catalogProvider)
        .asData
        ?.value
        .where((f) => f.spec.code == code)
        .firstOrNull
        ?.coverage;
    final stopped =
        p.status == FeatureProgressStatusEnum.rejected ||
        p.status == FeatureProgressStatusEnum.failed;
    final ready = p.status == FeatureProgressStatusEnum.ready;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _title(context, p, empty: ready && (coverage?.known ?? 0) == 0),
          if (p.reason != null && (stopped || !existing)) ...[
            const SizedBox(height: 8),
            Text(p.reason!, style: Theme.of(context).textTheme.bodySmall),
          ],
          if (!stopped && !ready) ...[const SizedBox(height: 16), _progress(context, p)],
          if (ready) ...[
            const SizedBox(height: 12),
            Text(_summary(coverage), style: Theme.of(context).textTheme.bodyMedium),
            if (coverage != null) ...[const SizedBox(height: 12), _Coverage(coverage)],
            const SizedBox(height: 16),
            _searchButton(context, p.spec?.titleRu),
          ],
        ],
      ),
    );
  }

  String _summary(FeatureInfoCoverage? c) {
    final head = existing ? 'Условие уже есть в поиске' : 'Посчитали для отелей вашей выдачи';
    if (c == null) return '$head.';
    if (c.known == 0) {
      return '$head, но открытые данные пока не ответили. Ответы появятся, когда их подтвердят отельеры.';
    }
    return '$head: ответ известен у ${c.known} из ${c.unitsTotal}.';
  }

  Widget _title(BuildContext context, FeatureProgress p, {required bool empty}) {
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
        _status(p.status, empty: empty),
      ],
    );
  }

  Widget _progress(BuildContext context, FeatureProgress p) {
    final value = p.total == 0 ? null : p.done / p.total; // задач ещё нет — бегущая шкала
    final label = p.total == 0 ? 'Готовим проверку отелей' : 'Проверено ${p.done} из ${p.total}';
    return Semantics(
      liveRegion: true,
      label: label,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          ClipRRect(
            borderRadius: Radii.s,
            child: LinearProgressIndicator(value: value, minHeight: 6),
          ),
          const SizedBox(height: 6),
          Text(label, style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    );
  }

  Widget _searchButton(BuildContext context, String? title) => Align(
    alignment: Alignment.centerLeft,
    child: FilledButton.icon(
      onPressed: title == null ? null : () => context.go('/?q=${Uri.encodeComponent(title)}'),
      icon: const Icon(Icons.search_rounded),
      label: const Text('Найти отели с этим условием'),
    ),
  );

  Widget _status(FeatureProgressStatusEnum s, {required bool empty}) => switch (s) {
    FeatureProgressStatusEnum.ready when empty => const MiniChip(
      icon: Icons.hourglass_empty_rounded,
      text: 'данных пока нет',
      ink: Palette.amber,
      background: Palette.amberTint,
    ),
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

/// Три числа с подписями словами: иконка без слова непонятна.
class _Coverage extends StatelessWidget {
  const _Coverage(this.c);

  final FeatureInfoCoverage c;

  @override
  Widget build(BuildContext context) => Wrap(
    spacing: 24,
    runSpacing: 8,
    children: [
      _Stat(Icons.check_circle_rounded, Palette.greenInk, c.known, 'известно'),
      _Stat(Icons.help_outline_rounded, Palette.ink2, c.unknown, 'неизвестно'),
      if (c.conflict > 0)
        _Stat(Icons.error_outline_rounded, Palette.amber, c.conflict, 'расходятся'),
    ],
  );
}

class _Stat extends StatelessWidget {
  const _Stat(this.icon, this.ink, this.value, this.label);

  final IconData icon;
  final Color ink;
  final int value;
  final String label;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Icon(icon, size: 18, color: ink),
      const SizedBox(width: 6),
      Text('$value', style: numeric(size: 16, weight: FontWeight.w700)),
      const SizedBox(width: 4),
      Text(label, style: Theme.of(context).textTheme.bodySmall),
    ],
  );
}
