import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/compare/compare_cell.dart';
import 'package:odin_app/features/compare/compare_table.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/tour/tour_target.dart';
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

  List<String> get _ids => widget.ids.split(',').where((s) => s.isNotEmpty).toList();

  @override
  Widget build(BuildContext context) {
    final narrow = MediaQuery.widthOf(context) < 600;
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1180),
        child: Padding(
          padding: EdgeInsets.fromLTRB(narrow ? 12 : 24, 8, narrow ? 12 : 24, 0),
          child: _ids.length < 2 ? _choose(context) : _content(narrow: narrow),
        ),
      ),
    );
  }

  /// Убрать отель: адрес и корзина сравнения меняются вместе, страница остаётся.
  void _remove(String id) {
    final selection = ref.read(compareSelectionProvider);
    if (selection.contains(id)) ref.read(compareSelectionProvider.notifier).toggle(id);
    context.go('/compare?ids=${(_ids..remove(id)).join(',')}');
  }

  Widget _choose(BuildContext context) => EmptyView(
    icon: Icons.compare_arrows_rounded,
    title: 'Выберите отели для сравнения',
    text: 'В выдаче отметьте от двух до трёх отелей',
    action: OutlinedButton(onPressed: () => context.go('/'), child: const Text('К поиску')),
  );

  Widget _content({required bool narrow}) => ref
      .watch(compareProvider(widget.ids))
      .when(
        loading: () =>
            const SingleChildScrollView(child: Skeleton(lines: 5, label: 'Готовим сравнение')),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(compareProvider(widget.ids))),
        data: (r) {
          final diff = r.rows.where(differsOnScreen).toList();
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _header(r, diff: diff.length, narrow: narrow),
              Expanded(child: _body(r, _onlyDiff ? diff : r.rows.toList())),
            ],
          );
        },
      );

  Widget _body(CompareResponse r, List<CompareRow> rows) {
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
    final pad = MediaQuery.widthOf(context) < 600 ? 8.0 : 20.0;
    return DecoratedBox(
      decoration: const BoxDecoration(
        color: Palette.surface,
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Padding(
        padding: EdgeInsets.fromLTRB(pad, pad + 4, pad, 0),
        child: CompareTable(
          hotels: r.hotels.toList(),
          rows: rows,
          onRemove: r.hotels.length > 2 ? _remove : null,
        ),
      ),
    );
  }

  /// Заголовок с итогом («3 отеля · различаются 12 из 30») и переключатель строк.
  Widget _header(CompareResponse r, {required int diff, required bool narrow}) {
    final all = r.rows.length;
    final title = Row(
      children: [
        IconButton(
          tooltip: 'Назад',
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.canPop() ? context.pop() : context.go('/'),
        ),
        const SizedBox(width: 4),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Сравнение',
                style: sans(size: narrow ? 22 : 26, weight: FontWeight.w700),
              ),
              Text(
                '${plural(r.hotels.length, ('отель', 'отеля', 'отелей'))} · различаются $diff из $all',
                style: sans(size: 13, color: Palette.ink2),
              ),
            ],
          ),
        ),
        if (!narrow) _toggle(diff, all),
      ],
    );
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: narrow
          ? Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [title, const SizedBox(height: 12), _toggle(diff, all)],
            )
          : title,
    );
  }

  Widget _toggle(int diff, int all) =>
      TourTarget(id: 'compare_toggle', child: _segments(diff, all));

  Widget _segments(int diff, int all) => SegmentedButton<bool>(
    showSelectedIcon: false,
    style: const ButtonStyle(visualDensity: VisualDensity.compact),
    segments: [
      ButtonSegment(value: true, label: Text('Различия · $diff')),
      ButtonSegment(value: false, label: Text('Все · $all')),
    ],
    selected: {_onlyDiff},
    onSelectionChanged: (s) => setState(() => _onlyDiff = s.first),
  );
}
