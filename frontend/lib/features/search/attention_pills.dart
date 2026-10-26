import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';

/// «Что стоит знать»: известный дискомфорт (стройка, толпы, шум квартала) предупреждаем
/// одной компактной иконкой с числом — карточку не загромождаем. Наведение (веб) и
/// долгий тап раскрывают список; тап ведёт на экран отеля с подробностями.
class AttentionPills extends StatelessWidget {
  const AttentionPills({required this.hotelId, required this.warnings, super.key});

  final String hotelId;
  final List<AttentionWarning> warnings;

  @override
  Widget build(BuildContext context) {
    if (warnings.isEmpty) return const SizedBox.shrink();
    final titles = [for (final w in warnings) w.title];
    return Semantics(
      label: 'Что стоит знать: ${titles.join(', ')}',
      button: true,
      child: ExcludeSemantics(
        child: Tooltip(
          message: '${titles.join('\n')}\nПодробнее — на экране отеля',
          waitDuration: const Duration(milliseconds: 250),
          child: InkWell(
            borderRadius: Radii.s,
            onTap: () => context.go('/hotel/$hotelId'),
            child: Container(
              constraints: const BoxConstraints(minHeight: 32),
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
              decoration: const ShapeDecoration(
                color: Palette.amberTint,
                shape: RoundedRectangleBorder(borderRadius: Radii.s),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.warning_amber_rounded, size: 18, color: Palette.amber),
                  const SizedBox(width: 5),
                  Text(
                    '${warnings.length}',
                    style: sans(size: 14, weight: FontWeight.w700, color: Palette.amber),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
