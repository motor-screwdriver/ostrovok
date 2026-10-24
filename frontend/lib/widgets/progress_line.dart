import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Линейный прогресс с подписью: «посчитано 158 из 412». Не путать с шкалой уверенности.
class ProgressLine extends StatelessWidget {
  const ProgressLine({required this.value, required this.label, super.key});

  final double value;
  final String label;

  @override
  Widget build(BuildContext context) {
    final v = value.clamp(0, 1).toDouble();
    return Semantics(
      label: label,
      value: '${(v * 100).round()} %',
      child: ExcludeSemantics(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            ClipRRect(
              borderRadius: radius,
              child: SizedBox(
                height: 8,
                child: Stack(
                  children: [
                    const ColoredBox(color: Palette.line, child: SizedBox.expand()),
                    FractionallySizedBox(
                      widthFactor: v,
                      child: const ColoredBox(color: Palette.blue, child: SizedBox.expand()),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: numeric(size: 12, weight: FontWeight.w400, color: Palette.ink2),
            ),
          ],
        ),
      ),
    );
  }
}
