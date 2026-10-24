import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';

const _fields = {
  'allowed': 'разрешено',
  'species': 'животные',
  'max_weight_kg': 'до, кг',
  'fee_eur_per_night': '€ за ночь',
  'from_floor': 'с этажа',
  'floor_from': 'с этажа',
  'floor_to': 'до этажа',
  'unit': 'сторона',
  'db': 'дБ',
  'quiet': 'тихо',
  'mbps': 'скорость',
  'rooms': 'номера',
};
const _species = {'dog': 'собаки', 'cat': 'кошки'};

/// Человеческое имя поля разбора; неизвестный ключ остаётся как есть.
String fieldLabel(String key) => _fields[key] ?? key;

String _show(Object? v) => switch (v) {
  true => 'да',
  false => 'нет',
  final num n => formatNumber(n),
  final List<dynamic> l => l.map((e) => _species[e] ?? '$e').join(', '),
  null => '—',
  _ => '$v',
};

/// Результат разбора ответа: плашки «поле: значение» или просьба уточнить.
class ParsedView extends StatelessWidget {
  const ParsedView({required this.question, super.key});

  final HotelierQuestion question;

  @override
  Widget build(BuildContext context) {
    final p = plain(question.parsed);
    final fields = p['fields'];
    final understood = p['understood'] != false && question.parsed != null;
    if (!understood) {
      return const Align(
        alignment: Alignment.centerRight,
        child: MiniChip(
          icon: Icons.priority_high_rounded,
          text: 'не понял — уточните',
          ink: Palette.amber,
          background: Palette.amberTint,
        ),
      );
    }
    return Wrap(
      alignment: WrapAlignment.end,
      spacing: 6,
      runSpacing: 6,
      children: [
        if (fields is Map)
          for (final e in fields.entries)
            MiniChip(
              icon: Icons.check_rounded,
              text: '${fieldLabel('${e.key}')}: ${_show(e.value)}',
              ink: Palette.greenInk,
              background: Palette.greenTint,
            ),
      ],
    );
  }
}
