import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';

/// «спрашивали 5 раз»: сколько поисков гостей за 30 дней упёрлись в этот признак. Нет спроса — ничего.
class DemandBadge extends StatelessWidget {
  const DemandBadge({required this.demand, super.key});

  final int? demand;

  @override
  Widget build(BuildContext context) {
    final n = demand ?? 0;
    if (n <= 0) return const SizedBox.shrink();
    return Tooltip(
      message: 'Гости искали это за последние 30 дней, пока ваш отель был в выдаче',
      child: MiniChip(
        icon: Icons.trending_up_rounded,
        text: 'спрашивали ${plural(n, ('раз', 'раза', 'раз'))}',
        ink: Palette.blueDark,
        background: Palette.blueTint,
      ),
    );
  }
}
