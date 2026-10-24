import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Компактная плашка: иконка + короткий текст на сером или тонированном фоне.
class MiniChip extends StatelessWidget {
  const MiniChip({
    required this.icon,
    required this.text,
    super.key,
    this.ink = Palette.ink2,
    this.background = Palette.page,
  });

  final IconData icon;
  final String text;
  final Color ink;
  final Color background;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(color: background, borderRadius: Radii.s),
    child: Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 5),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 16, color: ink),
          const SizedBox(width: 6),
          Flexible(
            child: Text(
              text,
              style: sans(size: 13, weight: FontWeight.w500, color: ink),
            ),
          ),
        ],
      ),
    ),
  );
}
