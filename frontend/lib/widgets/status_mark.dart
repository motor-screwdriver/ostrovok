import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Статус значения: совпало / не совпало / неизвестно / источники расходятся.
/// Различается иконкой и формой, а не только цветом (неизвестно — пунктирная рамка).
enum MatchStatus {
  match('совпало', Icons.check_rounded, Palette.greenInk, Palette.greenTint),
  mismatch('не совпало', Icons.close_rounded, Palette.red, Palette.redTint),
  unknown('неизвестно', Icons.question_mark_rounded, Palette.ink2, Palette.surface),
  conflict('источники расходятся', Icons.priority_high_rounded, Palette.amber, Palette.amberTint);

  const MatchStatus(this.label, this.icon, this.ink, this.tint);
  final String label;
  final IconData icon;
  final Color ink;
  final Color tint;

  static MatchStatus parse(String name) => switch (name) {
    'match' || 'known' => MatchStatus.match,
    'mismatch' => MatchStatus.mismatch,
    'conflict' => MatchStatus.conflict,
    _ => MatchStatus.unknown,
  };
}

/// Круглый значок статуса (иконка в круге), подпись — для скринридера и в подсказке.
class StatusMark extends StatelessWidget {
  const StatusMark(this.status, {super.key, this.size = 20, this.showLabel = false});

  final MatchStatus status;
  final double size;
  final bool showLabel;

  @override
  Widget build(BuildContext context) {
    final dot = Tooltip(
      message: status.label,
      child: Container(
        width: size,
        height: size,
        decoration: ShapeDecoration(
          color: status.tint,
          shape: CircleBorder(
            side: status == MatchStatus.unknown
                ? const BorderSide(color: Palette.ink3)
                : BorderSide.none,
          ),
        ),
        child: Icon(status.icon, size: size * 0.7, color: status.ink),
      ),
    );
    if (!showLabel) {
      return Semantics(
        label: status.label,
        child: ExcludeSemantics(child: dot),
      );
    }
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        dot,
        const SizedBox(width: 6),
        Text(
          status.label,
          style: sans(size: 13, weight: FontWeight.w500, color: status.ink),
        ),
      ],
    );
  }
}

/// Плашка признака: иконка + короткий текст, фон по статусу. Подробности — в подсказке.
class FeaturePill extends StatelessWidget {
  const FeaturePill({
    required this.icon,
    required this.text,
    required this.status,
    super.key,
    this.tooltip,
  });

  final IconData icon;
  final String text;
  final MatchStatus status;
  final String? tooltip;

  @override
  Widget build(BuildContext context) {
    final pill = _pill();
    return Semantics(
      label: '$text: ${status.label}${tooltip == null ? '' : '. $tooltip'}',
      child: ExcludeSemantics(
        child: tooltip == null ? pill : Tooltip(message: tooltip, child: pill),
      ),
    );
  }

  Widget _pill() {
    final unknown = status == MatchStatus.unknown;
    return Container(
      constraints: const BoxConstraints(minHeight: 32),
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: ShapeDecoration(
        color: status.tint,
        shape: RoundedRectangleBorder(
          borderRadius: Radii.s,
          side: unknown ? const BorderSide(color: Palette.line, width: 1.5) : BorderSide.none,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 18, color: status.ink),
          const SizedBox(width: 6),
          Flexible(
            child: Text(
              text,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: sans(
                size: 14,
                weight: FontWeight.w500,
                color: unknown ? Palette.ink2 : Palette.ink,
              ),
            ),
          ),
          if (status != MatchStatus.match) ...[
            const SizedBox(width: 4),
            Icon(status.icon, size: 14, color: status.ink),
          ],
        ],
      ),
    );
  }
}

/// Диагональная штриховка — знак «неизвестно» в схемах (компас, таблицы).
void paintHatch(Canvas canvas, Rect rect, Color color, {double step = 5}) {
  final p = Paint()
    ..color = color
    ..strokeWidth = 1;
  canvas
    ..save()
    ..clipRect(rect);
  for (var x = -rect.height; x < rect.width; x += step) {
    canvas.drawLine(
      Offset(rect.left + x, rect.bottom),
      Offset(rect.left + x + rect.height, rect.top),
      p,
    );
  }
  canvas.restore();
}
