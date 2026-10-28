import 'dart:math';

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';

/// Отображаемый текст ячейки: по нему сравниваем «только различия» (0,411 и 0,434 — одно и то же 0,4).
String cellText(CompareRowCellsInner? c, {String? unit, String? code}) {
  final v = c?.value?.value;
  if (c == null || c.status == CompareRowCellsInnerStatusEnum.unknown || v == null) return '—';
  return '${formatValue(v, unit: unit, code: code)}|${c.status.name}';
}

/// Различается ли строка на экране: значения после округления, а не сырые числа из API.
bool differsOnScreen(CompareRow row) =>
    row.differs &&
    row.cells.map((c) => cellText(c, unit: row.valueUnit, code: row.featureCode)).toSet().length >
        1;

/// Хорошо ли значение для гостя: «да» у обычного условия, «нет» у предупреждения (стройка, подъём).
/// Числа без направления (метры, проценты) — null: кто «лучше», решает гость.
bool? isGood(CompareRowCellsInner? c, {required bool attention}) {
  final v = c?.value?.value;
  if (c == null || c.status == CompareRowCellsInnerStatusEnum.unknown || v is! bool) return null;
  return v != attention;
}

/// Отели, у которых в строке лучший ответ: «да», а среди «да» — больше подходящих сторон.
/// Все одинаково хороши — победителя нет, подсветка ничего бы не сказала.
Set<String> bestInRow(CompareRow row, {required bool attention}) {
  final good = [
    for (final c in row.cells)
      if (isGood(c, attention: attention) ?? false) c,
  ];
  if (good.isEmpty) return const {};
  final top = good.map((c) => c.unitsPositive ?? 0).reduce(max);
  final best = {
    for (final c in good)
      if ((c.unitsPositive ?? 0) == top) c.hotelId,
  };
  return best.length == row.cells.length ? const {} : best;
}

/// Значение отеля в строке: вердикт словом с иконкой, ниже — стороны, номера и детали.
/// «Нет» у обычного условия серое, а не красное: отсутствие вида — не авария. Красное — только риски.
class CompareCell extends StatelessWidget {
  const CompareCell({
    required this.cell,
    required this.unit,
    super.key,
    this.code,
    this.attention = false,
  });

  final CompareRowCellsInner? cell;
  final String? unit;
  final String? code;
  final bool attention;

  @override
  Widget build(BuildContext context) {
    final c = cell;
    final value = c?.value?.value;
    if (c == null || c.status == CompareRowCellsInnerStatusEnum.unknown || value == null) {
      return const _Empty();
    }
    final parts = _parts(c);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        Row(
          children: [
            Flexible(
              child: _main(value, good: isGood(c, attention: attention)),
            ),
            if (c.status == CompareRowCellsInnerStatusEnum.conflict) ...[
              const SizedBox(width: 6),
              const Tooltip(
                message: 'источники расходятся',
                child: Icon(Icons.priority_high_rounded, size: 16, color: Palette.amber),
              ),
            ],
          ],
        ),
        if (parts.isNotEmpty) _Details(parts: parts),
      ],
    );
  }

  /// Как на экране отеля: «2 из 4 сторон», лучший фасад и детали; у «0 из 4» детали ничего не добавляют.
  List<String> _parts(CompareRowCellsInner c) {
    final total = c.unitsTotal;
    final positive = c.unitsPositive ?? 0;
    final none = total != null && positive == 0;
    final rooms = c.roomsPositive;
    return [
      if (total != null && !none) '$positive из $total сторон', // «нет · 0 из 4» — повтор
      if (c.roomsTotal != null && (rooms == null || rooms.isEmpty))
        'ни один из ${c.roomsTotal} номеров'
      else if (c.roomsTotal != null)
        'номера $rooms',
      if (!none && c.unitLabel != null && c.unitLabel!.isNotEmpty) c.unitLabel!,
      if (!none) ...detailParts(plain(c.details)),
    ];
  }

  Widget _main(Object value, {required bool? good}) {
    if (value is! bool) {
      return Text(
        formatValue(value, unit: unit, code: code),
        style: numeric(),
      );
    }
    final (icon, ink, word) = switch ((value, good)) {
      (_, true) => (Icons.check_circle_rounded, Palette.greenInk, attention ? 'нет' : 'да'),
      (true, _) => (Icons.warning_rounded, Palette.red, 'есть'), // предупреждение сработало
      _ => (
        Icons.remove_circle_outline_rounded,
        Palette.ink3,
        code == 'quiet_side' ? 'шумно' : 'нет',
      ),
    };
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 20, color: ink),
        const SizedBox(width: 6),
        Flexible(
          child: Text(
            word,
            style: sans(size: 15, weight: FontWeight.w600, color: ink),
          ),
        ),
      ],
    );
  }
}

class _Empty extends StatelessWidget {
  const _Empty();

  @override
  Widget build(BuildContext context) => Tooltip(
    message: 'Открытые данные не ответили',
    child: Text('нет данных', style: sans(size: 14, color: Palette.ink3)),
  );
}

class _Details extends StatelessWidget {
  const _Details({required this.parts});

  final List<String> parts;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: parts.join(' · '),
    child: Padding(
      padding: const EdgeInsets.only(top: 4),
      child: Text(
        parts.take(2).join(' · '),
        maxLines: 2,
        overflow: TextOverflow.ellipsis,
        style: sans(size: 13, color: Palette.ink2, height: 1.35),
      ),
    ),
  );
}
