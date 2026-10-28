import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/value_text.dart';
import 'package:odin_app/core/verification.dart';
import 'package:odin_app/features/hotel/evidence_view.dart';
import 'package:odin_app/features/hotelier/fact_actions.dart';
import 'package:odin_app/widgets/confidence_bar.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Одна строка «что система знает»: значок, название, значение, уверенность, два действия.
/// Нажатие раскрывает доказательства.
class FactRow extends StatefulWidget {
  const FactRow({required this.hotelId, required this.view, super.key, this.unitTitle = false});

  final String hotelId;
  final FeatureValueView view;

  /// Внутри группы по сторонам: заголовок — сторона («северный фасад»), признак уже назван выше.
  final bool unitTitle;

  @override
  State<FactRow> createState() => _FactRowState();
}

class _FactRowState extends State<FactRow> {
  var _open = false;

  @override
  Widget build(BuildContext context) {
    final v = widget.view;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, c) => InkWell(
            onTap: () => setState(() => _open = !_open),
            child: _line(context, v, wide: c.maxWidth >= 560),
          ),
        ),
        if (_open)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: EvidenceList(view: v),
          ),
      ],
    );
  }

  Widget _line(BuildContext context, FeatureValueView v, {required bool wide}) {
    final title = _title(context, v, wide: wide);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        children: [
          if (!widget.unitTitle) ...[
            Icon(featureIcon(v.featureCode, group: v.group), size: 22, color: Palette.ink2),
            const SizedBox(width: 12),
          ],
          Expanded(child: title),
          if (wide)
            SizedBox(
              width: 260,
              child: Text(valueText(v), textAlign: TextAlign.right, style: numeric()),
            ),
          const SizedBox(width: 12),
          if (hasConfidence(v)) ConfidenceBar(v.confidence) else const SizedBox(width: 40),
          const SizedBox(width: 4),
          FactActions(hotelId: widget.hotelId, view: v),
        ],
      ),
    );
  }

  /// Название (или сторона в группе), доверие к значению; на узком экране значение — тоже здесь.
  Widget _title(BuildContext context, FeatureValueView v, {required bool wide}) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Row(
        children: [
          Flexible(
            child: Text(
              widget.unitTitle ? v.unitLabel : v.title,
              style: Theme.of(context).textTheme.titleSmall,
            ),
          ),
          if (v.hasConflict) ...[
            const SizedBox(width: 6),
            const StatusMark(MatchStatus.conflict, size: 16),
          ],
        ],
      ),
      TrustLabel(view: v),
      if (!widget.unitTitle && v.unitLabel.isNotEmpty)
        Text(v.unitLabel, style: Theme.of(context).textTheme.bodySmall),
      if (!wide) Text(valueText(v), style: numeric(color: Palette.ink2)),
    ],
  );
}
