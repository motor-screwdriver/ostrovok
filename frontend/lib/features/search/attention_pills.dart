import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';

/// «Что стоит знать»: известный дискомфорт (стройка, толпы, шум квартала) — предупреждаем
/// в карточке, даже если о нём не спрашивали. Тап ведёт на экран отеля, где предупреждение
/// раскрыто со значением и доказательствами.
class AttentionPills extends StatelessWidget {
  const AttentionPills({required this.hotelId, required this.warnings, super.key});

  final String hotelId;
  final List<AttentionWarning> warnings;

  @override
  Widget build(BuildContext context) {
    if (warnings.isEmpty) return const SizedBox.shrink();
    return Wrap(spacing: 8, runSpacing: 8, children: [for (final w in warnings) _chip(context, w)]);
  }

  Widget _chip(BuildContext context, AttentionWarning w) => Semantics(
    label: 'Что стоит знать: ${w.title}',
    button: true,
    child: ExcludeSemantics(
      child: InkWell(
        borderRadius: Radii.s,
        onTap: () => context.go('/hotel/$hotelId'),
        child: Tooltip(
          message: 'Известно заранее — подробности на экране отеля',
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
                const SizedBox(width: 6),
                Flexible(
                  child: Text(
                    w.title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: sans(size: 14, weight: FontWeight.w500, color: Palette.amber),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
}
