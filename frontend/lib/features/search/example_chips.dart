import 'package:flutter/material.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Короткая подпись и иконка к каждому запросу из [exampleQueries] (тот же порядок).
const _meta = [
  ('Закат и тишина', Icons.wb_twilight_rounded),
  ('С собакой, рядом парк', Icons.pets_rounded),
  ('Аптека ночью и Wi-Fi', Icons.local_pharmacy_rounded),
  ('Зарядка для электромобиля', Icons.ev_station_rounded),
  ('Море, пляж 10 мин', Icons.beach_access_rounded),
];

/// Чипы-примеры: короткая подпись, полный запрос — в подсказке.
class ExampleChips extends StatelessWidget {
  const ExampleChips({required this.onPick, super.key, this.scroll = false, this.onBand = false});

  final ValueChanged<String> onPick;

  /// Одна горизонтально прокручиваемая строка (узкий экран).
  final bool scroll;

  /// Чипы на зелёной полосе: без рамки.
  final bool onBand;

  @override
  Widget build(BuildContext context) {
    final chips = [
      for (final (i, q) in exampleQueries.indexed)
        ActionChip(
          avatar: Icon(_meta[i].$2),
          label: Text(_meta[i].$1),
          tooltip: q,
          side: onBand ? BorderSide.none : null,
          onPressed: () => onPick(q),
        ),
    ];
    if (!scroll) return Wrap(spacing: 8, runSpacing: 8, children: chips);
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: [
          for (final c in chips) Padding(padding: const EdgeInsets.only(right: 8), child: c),
        ],
      ),
    );
  }
}
