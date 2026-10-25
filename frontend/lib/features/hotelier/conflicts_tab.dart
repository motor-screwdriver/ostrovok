import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotelier/fact_actions.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Вкладка «Конфликты»: факты, по которым источники не сошлись.
class ConflictsTab extends ConsumerWidget {
  const ConflictsTab({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(factsProvider(hotelId))
      .when(
        skipLoadingOnReload: true,
        loading: () => const Skeleton(lines: 2, label: 'Загружаем расхождения'),
        error: (e, _) => ErrorView(error: e, onRetry: () => ref.invalidate(factsProvider(hotelId))),
        data: (list) {
          final items = list.where((f) => f.hasConflict && f.conflict != null).toList();
          if (items.isEmpty) {
            return const EmptyView(
              icon: Icons.verified_rounded,
              title: 'Расхождений нет',
              text: 'Источники согласны',
            );
          }
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              for (final f in items) ...[
                _ConflictCard(hotelId: hotelId, view: f),
                const SizedBox(height: 12),
              ],
            ],
          );
        },
      );
}

class _ConflictCard extends StatelessWidget {
  const _ConflictCard({required this.hotelId, required this.view});

  final String hotelId;
  final FeatureValueView view;

  @override
  Widget build(BuildContext context) {
    final v = view;
    return Panel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Icon(featureIcon(v.featureCode, group: v.group), size: 20, color: Palette.blue),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(v.title, style: Theme.of(context).textTheme.titleSmall),
                    if (v.unitLabel.isNotEmpty)
                      Text(v.unitLabel, style: Theme.of(context).textTheme.bodySmall),
                  ],
                ),
              ),
              FactActions(hotelId: hotelId, view: v),
            ],
          ),
          const SizedBox(height: 4),
          for (final c in v.conflict!.values)
            _SourceRow(value: c, unit: v.valueUnit, code: v.featureCode),
        ],
      ),
    );
  }
}

class _SourceRow extends StatelessWidget {
  const _SourceRow({required this.value, required this.unit, this.code});

  final ConflictValue value;
  final String? unit;
  final String? code;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 6),
    child: Row(
      children: [
        Tooltip(
          message: methodLabel(value.method),
          child: Icon(methodIcon(value.method), size: 20, color: Palette.ink2),
        ),
        const SizedBox(width: 12),
        Expanded(child: Text(sourceLabel(value.source_))),
        Text(
          formatValue(value.value, unit: unit, code: code),
          style: numeric(),
        ),
      ],
    ),
  );
}
