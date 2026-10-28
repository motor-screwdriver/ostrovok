import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';
import 'package:odin_app/features/tour/tour_target.dart';
import 'package:odin_app/widgets/hotel_photo.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Выбор отеля в демо-кабинете (без логина): поиск по названию, сначала отели с вопросами.
class HotelPicker extends StatefulWidget {
  const HotelPicker({required this.hotels, super.key});

  final List<HotelierHotel> hotels;

  @override
  State<HotelPicker> createState() => _HotelPickerState();
}

class _HotelPickerState extends State<HotelPicker> {
  var _query = '';

  List<HotelierHotel> get _shown {
    final q = _query.trim().toLowerCase();
    final list = widget.hotels.where((h) => h.hotel.name.toLowerCase().contains(q)).toList()
      ..sort((a, b) => b.openQuestions.compareTo(a.openQuestions));
    return list;
  }

  @override
  Widget build(BuildContext context) {
    final shown = _shown;
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 720),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            const _Intro(),
            const SizedBox(height: 24),
            TourTarget(
              id: 'hotelier_search',
              child: TextField(
                onChanged: (v) => setState(() => _query = v),
                decoration: const InputDecoration(
                  hintText: 'Название вашего отеля',
                  prefixIcon: Icon(Icons.search_rounded),
                ),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Сначала отели, где у нас больше всего вопросов · демо без входа',
              style: sans(size: 12, color: Palette.ink3),
            ),
            const SizedBox(height: 12),
            if (shown.isEmpty)
              const EmptyView(title: 'Ничего не нашли', text: 'Попробуйте другое название')
            else
              _HotelList(hotels: shown),
          ],
        ),
      ),
    );
  }
}

class _HotelList extends StatelessWidget {
  const _HotelList({required this.hotels});

  final List<HotelierHotel> hotels;

  @override
  Widget build(BuildContext context) => Panel(
    padding: EdgeInsets.zero,
    child: Column(
      children: [
        for (var i = 0; i < hotels.length; i++) ...[
          if (i > 0) const Divider(),
          TourTarget(
            id: 'hotelier_list',
            enabled: i == 0,
            child: _HotelRow(hotel: hotels[i]),
          ),
        ],
      ],
    ),
  );
}

class _HotelRow extends StatelessWidget {
  const _HotelRow({required this.hotel});

  final HotelierHotel hotel;

  @override
  Widget build(BuildContext context) {
    final n = hotel.openQuestions;
    return Semantics(
      button: true,
      label: '${hotel.hotel.name}, вопросов: $n',
      excludeSemantics: true,
      child: InkWell(
        onTap: () => context.go('/hotelier?hotel=${hotel.hotel.id}'),
        borderRadius: Radii.m,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 64),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
            child: Row(
              children: [
                HotelPhoto(url: hotel.hotel.photoUrl, width: 52, height: 52),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(hotel.hotel.name, style: sans(size: 15, weight: FontWeight.w600)),
                      if (hotel.hotel.district != null)
                        Text(hotel.hotel.district!, style: sans(size: 13, color: Palette.ink2)),
                    ],
                  ),
                ),
                _Count(n),
                const SizedBox(width: 4),
                const Icon(Icons.chevron_right_rounded, color: Palette.ink3),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Count extends StatelessWidget {
  const _Count(this.n);

  final int n;

  @override
  Widget build(BuildContext context) => MiniChip(
    icon: n > 0 ? Icons.help_outline_rounded : Icons.check_rounded,
    text: n == 0
        ? 'всё заполнено'
        : MediaQuery.widthOf(context) < 600
        ? '$n' // на телефоне название важнее подписи
        : plural(n, ('вопрос', 'вопроса', 'вопросов')),
    ink: n > 0 ? Palette.blue : Palette.greenInk,
    background: n > 0 ? Palette.blueTint : Palette.greenTint,
  );
}

class _Intro extends StatelessWidget {
  const _Intro();

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text('Кабинет отельера', style: sans(size: 28, weight: FontWeight.w700)),
      const SizedBox(height: 8),
      Text(
        'Гости ищут то, чего мы о вашем отеле пока не знаем. '
        'Ответьте на вопросы, и отель начнёт находиться по этим запросам.',
        style: sans(size: 15, color: Palette.ink2, height: 1.45),
      ),
      const SizedBox(height: 20),
      const _Steps(),
    ],
  );
}

/// Как это работает — три шага одной строкой: отельер сразу понимает, что от него нужно и зачем.
class _Steps extends StatelessWidget {
  const _Steps();

  static const _items = [
    'Найдите свой отель',
    'Ответьте на вопросы гостей',
    'Отель находят по новым запросам',
  ];

  @override
  Widget build(BuildContext context) => Wrap(
    spacing: 20,
    runSpacing: 10,
    children: [
      for (final (i, text) in _items.indexed)
        Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            CircleAvatar(
              radius: 13,
              backgroundColor: Palette.blueTint,
              child: Text(
                '${i + 1}',
                style: sans(size: 12, weight: FontWeight.w700, color: Palette.blue),
              ),
            ),
            const SizedBox(width: 8),
            Text(text, style: sans(size: 14, color: Palette.ink)),
          ],
        ),
    ],
  );
}
