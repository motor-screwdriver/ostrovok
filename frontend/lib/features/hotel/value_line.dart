import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/value_text.dart';
import 'package:odin_app/core/verification.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';
import 'package:odin_app/features/hotel/evidence_view.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/widgets/confidence_bar.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Одна единица (сторона, этаж или отель целиком) с раскрывающимся доказательством.
class ValueLine extends StatefulWidget {
  const ValueLine({
    required this.view,
    required this.showUnit,
    super.key,
    this.actions,
    this.label,
  });

  final FeatureValueView view;
  final bool showUnit;
  final Widget? actions;

  /// Подпись единицы вместо `unitLabel` из API.
  final String? label;

  @override
  State<ValueLine> createState() => _ValueLineState();
}

class _ValueLineState extends State<ValueLine> {
  var _open = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (EvidenceHighlight.touches(context, widget.view)) _open = true;
  }

  @override
  Widget build(BuildContext context) {
    final v = widget.view;
    final unit = widget.label ?? v.unitLabel;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _header(v, unit),
        TrustLabel(view: v),
        if (_open) ...[EvidenceList(view: v), ?widget.actions],
      ],
    );
  }

  Widget _header(FeatureValueView v, String unit) {
    final text = valueText(v);
    final conflict = isConflict(v);
    return Semantics(
      button: true,
      expanded: _open,
      label: '${v.title}${widget.showUnit ? ', $unit' : ''}: $text',
      excludeSemantics: true,
      child: InkWell(
        onTap: () => setState(() => _open = !_open),
        borderRadius: Radii.s,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 44),
          child: Row(children: _cells(v, unit, text, conflict: conflict)),
        ),
      ),
    );
  }

  List<Widget> _cells(FeatureValueView v, String unit, String text, {required bool conflict}) => [
    if (conflict) ...[const StatusMark(MatchStatus.conflict, size: 18), const SizedBox(width: 6)],
    Expanded(
      child: Text(
        widget.showUnit ? unit : text,
        style: widget.showUnit ? sans(size: 14, color: Palette.ink2) : numeric(),
      ),
    ),
    if (widget.showUnit)
      Flexible(
        child: Text(
          conflict ? 'расходятся' : text,
          textAlign: TextAlign.end,
          style: numeric(size: 14, color: conflict ? Palette.amber : Palette.ink),
        ),
      ),
    if (hasConfidence(v)) ...[const SizedBox(width: 8), ConfidenceBar(v.confidence, width: 32)],
    Icon(_open ? Icons.expand_less_rounded : Icons.expand_more_rounded, color: Palette.ink2),
  ];
}
