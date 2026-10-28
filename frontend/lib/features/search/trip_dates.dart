import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';

/// Даты поездки для поиска: сезонные признаки (море, медузы, круизы, пыльца, события) считаются на эти месяцы.
/// null — дат нет; тогда сервер берёт месяц из текста запроса («в августе»), если он там есть.
class TripDatesNotifier extends Notifier<DateTimeRange?> {
  @override
  DateTimeRange? build() => null;

  // Отдельный метод, а не сеттер: Notifier.state нельзя присвоить снаружи.
  // ignore: use_setters_to_change_properties
  void set(DateTimeRange? range) => state = range;
}

final NotifierProvider<TripDatesNotifier, DateTimeRange?> tripDatesProvider =
    NotifierProvider<TripDatesNotifier, DateTimeRange?>(TripDatesNotifier.new);

/// Даты в запрос поиска (date_from/date_to), если выбраны.
void applyTrip(SearchRequestBuilder b, DateTimeRange? range) {
  if (range == null) return;
  b
    ..dateFrom = range.start.toDate()
    ..dateTo = range.end.toDate();
}

const _months = [
  'янв',
  'фев',
  'мар',
  'апр',
  'мая',
  'июн',
  'июл',
  'авг',
  'сен',
  'окт',
  'ноя',
  'дек',
];

/// «3–10 авг», «28 июл – 4 авг»; один день — «3 авг».
String tripLabel(DateTimeRange r) {
  final a = r.start;
  final b = r.end;
  if (a.year == b.year && a.month == b.month) {
    return a.day == b.day
        ? '${a.day} ${_months[a.month - 1]}'
        : '${a.day}–${b.day} ${_months[a.month - 1]}';
  }
  return '${a.day} ${_months[a.month - 1]} – ${b.day} ${_months[b.month - 1]}';
}

/// Кнопка «Даты» рядом с «Найти»: выбор диапазона, крестик сбрасывает.
/// [compact] — узкий экран: только значок, выбранные даты в подсказке.
class TripDatesButton extends ConsumerWidget {
  const TripDatesButton({required this.height, super.key, this.compact = false});

  final double height;
  final bool compact;

  Future<void> _pick(BuildContext context, WidgetRef ref) async {
    final now = DateUtils.dateOnly(DateTime.now());
    final picked = await showDateRangePicker(
      context: context,
      firstDate: now,
      lastDate: now.add(const Duration(days: 366)),
      initialDateRange: ref.read(tripDatesProvider),
      helpText: 'Даты поездки',
      saveText: 'Готово',
    );
    if (picked != null) ref.read(tripDatesProvider.notifier).set(picked);
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final range = ref.watch(tripDatesProvider);
    if (compact) {
      return IconButton(
        tooltip: range == null ? 'Даты поездки' : tripLabel(range),
        isSelected: range != null,
        onPressed: () => _pick(context, ref),
        icon: const Icon(Icons.event_rounded, color: Palette.ink2),
        selectedIcon: const Icon(Icons.event_available_rounded, color: Palette.blue),
      );
    }
    return SizedBox(
      height: height,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Tooltip(
            message: 'Сезонные признаки — на месяцы поездки',
            child: OutlinedButton.icon(
              style: OutlinedButton.styleFrom(backgroundColor: Palette.surface),
              onPressed: () => _pick(context, ref),
              icon: const Icon(Icons.event_rounded, size: 20),
              label: Text(range == null ? 'Даты' : tripLabel(range)),
            ),
          ),
          if (range != null)
            IconButton(
              tooltip: 'Без дат',
              onPressed: () => ref.read(tripDatesProvider.notifier).set(null),
              icon: const Icon(Icons.close_rounded, size: 20),
            ),
        ],
      ),
    );
  }
}
