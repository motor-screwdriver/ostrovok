import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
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
            Text('Кабинет отельера', style: Theme.of(context).textTheme.headlineSmall),
            const SizedBox(height: 4),
            Text(
              'Найдите свой отель: подтвердите или поправьте, что о нём собрали. Цифра рядом: сколько у нас к вам вопросов. Демо без входа.',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 16),
            TextField(
              onChanged: (v) => setState(() => _query = v),
              decoration: const InputDecoration(
                hintText: 'Найти отель',
                prefixIcon: Icon(Icons.search_rounded),
              ),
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
          _HotelRow(hotel: hotels[i]),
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
                const Icon(Icons.apartment_rounded, size: 24, color: Palette.ink2),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(hotel.hotel.name, style: Theme.of(context).textTheme.titleSmall),
                      if (hotel.hotel.district != null)
                        Text(hotel.hotel.district!, style: Theme.of(context).textTheme.bodySmall),
                    ],
                  ),
                ),
                _Count(n),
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
  Widget build(BuildContext context) => n > 0
      ? Tooltip(
          message: 'Вопросов к отелю: $n',
          child: Badge(
            label: Text('$n'),
            backgroundColor: Palette.blue,
            largeSize: 22,
            padding: const EdgeInsets.symmetric(horizontal: 8),
            textStyle: sans(size: 13, weight: FontWeight.w700, color: Colors.white),
          ),
        )
      : const Tooltip(
          message: 'Вопросов нет',
          child: Icon(Icons.check_circle_rounded, size: 22, color: Palette.greenInk),
        );
}
