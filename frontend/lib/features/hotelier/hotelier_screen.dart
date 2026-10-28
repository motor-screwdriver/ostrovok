import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/hotelier_token.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/hotelier/cabinet_header.dart';
import 'package:odin_app/features/hotelier/conflicts_tab.dart';
import 'package:odin_app/features/hotelier/facts_tab.dart';
import 'package:odin_app/features/hotelier/hotelier_picker.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';
import 'package:odin_app/features/hotelier/passport_tab.dart';
import 'package:odin_app/features/hotelier/question_group.dart';
import 'package:odin_app/features/hotelier/rooms_form.dart';
import 'package:odin_app/features/tour/tour_target.dart';
import 'package:odin_app/widgets/states.dart';

/// Кабинет отельера: выбор отеля (демо без логина) -> вопросы, конфликты, данные.
class HotelierScreen extends ConsumerStatefulWidget {
  const HotelierScreen({super.key, this.hotelId, this.token});

  final String? hotelId;

  /// Токен из ссылки отельера: запоминаем и убираем из адреса, чтобы он не светился в строке браузера.
  final String? token;

  @override
  ConsumerState<HotelierScreen> createState() => _HotelierScreenState();
}

class _HotelierScreenState extends ConsumerState<HotelierScreen> {
  @override
  void initState() {
    super.initState();
    final (id, token) = (widget.hotelId, widget.token);
    if (id == null || token == null || token.isEmpty) return;
    ref.read(hotelierTokensProvider).remember(id, token);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) context.go('/hotelier?hotel=$id');
    });
  }

  @override
  Widget build(BuildContext context) {
    final id = widget.hotelId;
    if (id != null) return _Cabinet(hotelId: id);
    return ref
        .watch(hotelierHotelsProvider)
        .when(
          loading: () =>
              const SingleChildScrollView(child: Skeleton(lines: 4, label: 'Загружаем отели')),
          error: (e, _) =>
              ErrorView(error: e, onRetry: () => ref.invalidate(hotelierHotelsProvider)),
          data: (list) => list.isEmpty
              ? const EmptyView(
                  icon: Icons.apartment_rounded,
                  title: 'Отелей пока нет',
                  text: 'Когда данные загрузятся, они появятся здесь',
                )
              : HotelPicker(hotels: list),
        );
  }
}

/// Контроллер вкладок живёт здесь: вкладка «Паспорт» переключает его кнопками действий.
class _Cabinet extends ConsumerStatefulWidget {
  const _Cabinet({required this.hotelId});

  final String hotelId;

  @override
  ConsumerState<_Cabinet> createState() => _CabinetState();
}

class _CabinetState extends ConsumerState<_Cabinet> with SingleTickerProviderStateMixin {
  late final TabController _tabs = TabController(length: 5, vsync: this);

  @override
  void initState() {
    super.initState();
    // Программное переключение (из вкладки «Паспорт») и назад — через провайдер.
    ref.listenManual(cabinetTabProvider, (_, i) => _tabs.index != i ? _tabs.animateTo(i) : null);
    _tabs.addListener(() => ref.read(cabinetTabProvider.notifier).tab = _tabs.index);
  }

  @override
  void dispose() {
    _tabs.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final hotelId = widget.hotelId;
    final hotels = ref.watch(hotelierHotelsProvider).asData?.value;
    final hotel = hotels?.where((h) => h.hotel.id == hotelId).firstOrNull?.hotel;
    final questions = ref.watch(questionsProvider(hotelId)).asData?.value;
    final facts = ref.watch(factsProvider(hotelId)).asData?.value;
    final passport = ref.watch(passportProvider(hotelId)).asData?.value;
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 880),
        child: Column(
          children: [
            CabinetHeader(hotelId: hotelId, hotel: hotel),
            TourTarget(
              id: 'cabinet_tabs',
              child: _tabsBar(context, questions: questions, facts: facts, passport: passport),
            ),
            Expanded(
              child: TabBarView(
                controller: _tabs,
                children: [
                  _QuestionsTab(hotelId: hotelId),
                  ConflictsTab(hotelId: hotelId),
                  FactsTab(hotelId: hotelId),
                  PassportTab(hotelId: hotelId),
                  RoomsFormSection(hotelId: hotelId),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// На узком экране пять табов не растягиваются, а наезжают друг на друга — даём прокрутку.
  Widget _tabsBar(
    BuildContext context, {
    required List<HotelierQuestion>? questions,
    required List<FeatureValueView>? facts,
    required HotelierPassport? passport,
  }) => TabBar(
    controller: _tabs,
    isScrollable: true,
    tabAlignment: TabAlignment.start,
    padding: const EdgeInsets.symmetric(horizontal: 8),
    tabs: [
      _tab('Вопросы', questions?.where(_isOpen).length),
      _tab('Расхождения', facts?.where((f) => f.hasConflict).length),
      const Tab(text: 'Данные'),
      _tab('Паспорт', passport?.missedQueries.length),
      const Tab(text: 'Номера'),
    ],
  );

  static bool _isOpen(HotelierQuestion q) => q.status == HotelierQuestionStatusEnum.open;

  static Tab _tab(String text, int? count) => Tab(
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(text),
        if (count != null) ...[
          const SizedBox(width: 6),
          DecoratedBox(
            decoration: BoxDecoration(
              color: count > 0 ? Palette.blueTint : Palette.page,
              borderRadius: Radii.s,
            ),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 1),
              child: Text(
                '$count',
                style: sans(
                  size: 13,
                  weight: FontWeight.w600,
                  color: count > 0 ? Palette.blue : Palette.ink3,
                ),
              ),
            ),
          ),
        ],
      ],
    ),
  );
}

class _QuestionsTab extends ConsumerWidget {
  const _QuestionsTab({required this.hotelId});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(questionsProvider(hotelId))
      .when(
        skipLoadingOnReload: true,
        loading: () => const Skeleton(lines: 2, label: 'Загружаем вопросы'),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(questionsProvider(hotelId))),
        data: (list) => list.isEmpty
            ? const EmptyView(
                icon: Icons.task_alt_rounded,
                title: 'Вопросов нет',
                text: 'Всё нужное уже известно',
              )
            : ListView(
                padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
                children: [
                  TourTarget(
                    id: 'cabinet_impact',
                    child: CabinetImpact(questions: list),
                  ),
                  const SizedBox(height: 16),
                  for (final (i, q) in questionWidgets(list).indexed)
                    TourTarget(id: 'cabinet_question', enabled: i == 0, child: q),
                ],
              ),
      );
}
