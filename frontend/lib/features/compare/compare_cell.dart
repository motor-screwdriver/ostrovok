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

/// Значение отеля в строке сравнения: да — галочка, нет — красный крест, число — цифрами, пусто — «—».
class CompareCell extends StatelessWidget {
  const CompareCell({required this.cell, required this.unit, super.key, this.code});

  final CompareRowCellsInner? cell;
  final String? unit;
  final String? code;

  @override
  Widget build(BuildContext context) {
    final c = cell;
    final value = c?.value?.value;
    if (c == null || c.status == CompareRowCellsInnerStatusEnum.unknown || value == null) {
      return const _Empty();
    }
    // Как на экране отеля: «2 из 4 сторон», а лучший фасад и детали — в подсказке.
    final total = c.unitsTotal;
    final positive = c.unitsPositive ?? 0;
    final none =
        total != null && positive == 0; // «0 из 4 сторон»: фасад и его детали ничего не добавляют
    final rooms = c.roomsPositive;
    final parts = [
      if (total != null) '$positive из $total сторон',
      if (c.roomsTotal != null && (rooms == null || rooms.isEmpty))
        'ни один из ${c.roomsTotal} номеров'
      else if (c.roomsTotal != null)
        'номера $rooms',
      if (!none && c.unitLabel != null && c.unitLabel!.isNotEmpty) c.unitLabel!,
      if (!none) ...detailParts(plain(c.details)),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Flexible(child: _main(value)),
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

  Widget _main(Object value) => switch (value) {
    true => const Icon(
      Icons.check_circle_rounded,
      size: 22,
      color: Palette.greenInk,
      semanticLabel: 'да',
    ),
    false => Tooltip(
      message: code == 'quiet_side' ? 'шумно' : 'нет',
      child: Icon(
        Icons.cancel_rounded,
        size: 22,
        color: Palette.red,
        semanticLabel: code == 'quiet_side' ? 'шумно' : 'нет',
      ),
    ),
    _ => Text(
      formatValue(value, unit: unit, code: code),
      style: numeric(),
    ),
  };
}

class _Empty extends StatelessWidget {
  const _Empty();

  @override
  Widget build(BuildContext context) => Tooltip(
    message: 'нет данных',
    child: Semantics(
      label: 'нет данных',
      child: Text('—', style: sans(size: 17, color: Palette.ink3)),
    ),
  );
}

class _Details extends StatelessWidget {
  const _Details({required this.parts});

  final List<String> parts;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: parts.join(' · '),
    child: Padding(
      padding: const EdgeInsets.only(top: 2),
      child: Text(
        parts.take(2).join(' · '),
        maxLines: 2,
        overflow: TextOverflow.ellipsis,
        style: Theme.of(context).textTheme.bodySmall,
      ),
    ),
  );
}
