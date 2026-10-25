import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/compare/compare_cell.dart';
import 'package:odin_app/features/compare/compare_table.dart';
import 'package:odin_app/widgets/states.dart';

final compareProvider = FutureProvider.family<CompareResponse, String>((ref, ids) async {
  final r = await ref.watch(apiProvider).getHotelsApi().compareHotels(ids: ids);
  return r.data!;
});

/// Сравнение отелей: по умолчанию только строки, где значения различаются.
class CompareScreen extends ConsumerStatefulWidget {
  const CompareScreen({required this.ids, super.key});

  final String ids;

  @override
  ConsumerState<CompareScreen> createState() => _CompareScreenState();
}

class _CompareScreenState extends ConsumerState<CompareScreen> {
  var _onlyDiff = true;

  @override
  Widget build(BuildContext context) {
    final count = widget.ids.split(',').where((s) => s.isNotEmpty).length;
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1180),
        child: Column(
          children: [
            _header(context),
            Expanded(child: count < 2 ? _choose(context) : _content()),
          ],
        ),
      ),
    );
  }

  Widget _header(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(8, 12, 16, 8),
    child: Row(
      children: [
        IconButton(
          tooltip: 'Назад',
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.canPop() ? context.pop() : context.go('/'),
        ),
        Expanded(child: Text('Сравнение', style: Theme.of(context).textTheme.headlineSmall)),
        FilterChip(
          label: const Text('Только различия'),
          selected: _onlyDiff,
          avatar: _onlyDiff ? const Icon(Icons.check_rounded) : null,
          onSelected: (v) => setState(() => _onlyDiff = v),
        ),
      ],
    ),
  );

  Widget _choose(BuildContext context) => EmptyView(
    icon: Icons.compare_arrows_rounded,
    title: 'Выберите отели для сравнения',
    text: 'В выдаче отметьте от двух до трёх отелей',
    action: OutlinedButton(onPressed: () => context.go('/'), child: const Text('К поиску')),
  );

  Widget _content() => ref
      .watch(compareProvider(widget.ids))
      .when(
        loading: () =>
            const SingleChildScrollView(child: Skeleton(lines: 5, label: 'Готовим сравнение')),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(compareProvider(widget.ids))),
        data: (r) {
          final rows = _onlyDiff ? r.rows.where(differsOnScreen).toList() : r.rows.toList();
          if (r.rows.isEmpty) {
            return const EmptyView(
              icon: Icons.inventory_2_outlined,
              title: 'Сравнивать нечего',
              text: 'У выбранных отелей нет общих характеристик',
            );
          }
          if (rows.isEmpty) {
            return const EmptyView(
              icon: Icons.done_all_rounded,
              title: 'Различий нет',
              text: 'Отели совпадают по всем характеристикам',
            );
          }
          return CompareTable(hotels: r.hotels.toList(), rows: rows);
        },
      );
}
