import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/query_bar.dart';
import 'package:odin_app/features/search/results_header.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/search/search_results.dart';
import 'package:odin_app/widgets/hotel_map.dart';

const _wideBreakpoint = 900.0;
const _listWidth = 560.0;

/// Поиск. Широкий экран: зелёная полоса поиска, ниже список слева и карта справа.
/// Узкий (mobile): карта на весь экран, поверх поле поиска и шторка с результатами.
class SearchScreen extends ConsumerStatefulWidget {
  const SearchScreen({super.key, this.initialQuery});

  /// Запрос из адреса (`/?q=...`): ссылкой можно поделиться, а скриншоты воспроизводимы.
  final String? initialQuery;

  @override
  ConsumerState<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends ConsumerState<SearchScreen> {
  @override
  void initState() {
    super.initState();
    final q = widget.initialQuery;
    if (q != null && q.isNotEmpty) {
      unawaited(Future.microtask(() => ref.read(queryProvider.notifier).submit(q)));
    }
  }

  void _select(String id) {
    ref.read(focusedHotelProvider.notifier).focus(id);
    ref.read(scrollTargetProvider.notifier).jump(id);
  }

  @override
  Widget build(BuildContext context) {
    final wide = MediaQuery.sizeOf(context).width >= _wideBreakpoint;
    final res = ref.watch(searchProvider).asData?.value;
    final selectable =
        res != null &&
        !searchRejected(res) &&
        (res.results.isNotEmpty ||
            queryUnderstood(res.parsed) ||
            res.pendingFeatures.any((p) => p.status != PendingFeatureStatusEnum.rejected));
    final hotels = [if (res != null && selectable) ...res.results.map((r) => r.hotel)];
    if (res != null && !selectable) {
      return const Column(
        children: [
          QueryBar(),
          Expanded(child: SearchResults()),
        ],
      );
    }
    final map = HotelMap(
      key: ValueKey(hotels.map((h) => h.id).join()),
      hotels: hotels,
      focusedId: ref.watch(focusedHotelProvider),
      onSelect: _select,
    );
    return wide ? _Wide(map: map) : _Narrow(map: map, empty: res == null);
  }
}

class _Wide extends StatelessWidget {
  const _Wide({required this.map});

  final Widget map;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const QueryBar(),
        Expanded(
          child: Row(
            children: [
              const SizedBox(width: _listWidth, child: SearchResults()),
              Expanded(child: map),
            ],
          ),
        ),
      ],
    );
  }
}

class _Narrow extends StatefulWidget {
  const _Narrow({required this.map, required this.empty});

  final Widget map;

  /// До первого поиска на карте нечего смотреть: шторка с приветствием выше, кнопка примера видна сразу.
  final bool empty;

  @override
  State<_Narrow> createState() => _NarrowState();
}

class _NarrowState extends State<_Narrow> {
  final _sheet = DraggableScrollableController();

  double get _rest => widget.empty ? 0.62 : 0.5;

  @override
  void didUpdateWidget(_Narrow old) {
    super.didUpdateWidget(old);
    // Приветствие → выдача: шторка плавно опускается, а не пересоздаётся скачком.
    if (old.empty != widget.empty && _sheet.isAttached) {
      _sheet.animateTo(
        _rest,
        duration: const Duration(milliseconds: 320),
        curve: Curves.easeOutQuart,
      );
    }
  }

  @override
  void dispose() {
    _sheet.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        Positioned.fill(child: widget.map),
        const Align(alignment: Alignment.topCenter, child: QueryBar(band: false)),
        DraggableScrollableSheet(
          controller: _sheet,
          initialChildSize: _rest,
          minChildSize: 0.15,
          maxChildSize: 0.92,
          snap: true,
          snapSizes: const [0.15, 0.5, 0.92],
          snapAnimationDuration: const Duration(milliseconds: 260),
          builder: (context, scroll) => DecoratedBox(
            decoration: const BoxDecoration(
              color: Palette.page, // белые карточки на сером, как на широком экране
              borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
              boxShadow: [
                BoxShadow(color: Color(0x1F000000), blurRadius: 16, offset: Offset(0, -2)),
              ],
            ),
            child: SearchResults(controller: scroll, sheet: true),
          ),
        ),
      ],
    );
  }
}
