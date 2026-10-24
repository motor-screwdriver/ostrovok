import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';

/// Уверенность — четыре деления (как индикатор сигнала), без процента в бейдже.
/// Процент — в подсказке и для скринридера.
class ConfidenceBar extends StatelessWidget {
  const ConfidenceBar(this.value, {super.key, this.width = 40});

  final num value;
  final double width;

  @override
  Widget build(BuildContext context) {
    final v = value.clamp(0, 1).toDouble();
    final filled = v <= 0 ? 0 : (v * 4).ceil().clamp(1, 4);
    const gap = 2.0;
    final seg = (width - gap * 3) / 4;
    return Semantics(
      label: 'уверенность ${confidenceWord(v)}, ${confidencePercent(v)}',
      child: ExcludeSemantics(
        child: Tooltip(
          message: 'Уверенность ${confidenceWord(v)} · ${confidencePercent(v)}',
          child: SizedBox(
            width: width,
            height: 14,
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                for (var i = 0; i < 4; i++) ...[
                  if (i > 0) const SizedBox(width: gap),
                  Container(
                    width: seg,
                    height: 5.0 + i * 3,
                    decoration: BoxDecoration(
                      color: i < filled ? Palette.blue : Palette.line,
                      borderRadius: const BorderRadius.all(Radius.circular(1.5)),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
