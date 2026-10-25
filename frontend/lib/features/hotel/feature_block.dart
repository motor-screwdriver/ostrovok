import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/verification.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';
import 'package:odin_app/features/hotel/evidence_view.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/features/hotel/unit_names.dart';
import 'package:odin_app/features/hotel/value_line.dart';
import 'package:odin_app/widgets/confidence_bar.dart';
import 'package:odin_app/widgets/status_mark.dart';

export 'package:odin_app/features/hotel/value_line.dart' show ValueLine;

/// Признак одной строкой: иконка, название, сводка значения; раскрытие — детали и доказательства.
/// Несколько единиц (фасады, этажи) сворачиваются в одну сводку, список по единицам — в раскрытии.
class FeatureBlock extends StatefulWidget {
  const FeatureBlock({
    required this.title,
    required this.views,
    super.key,
    this.actions,
    this.units = const {},
  });

  final String title;
  final List<FeatureValueView> views;

  /// Дополнительные кнопки под значением (кабинет отельера).
  final Widget Function(FeatureValueView)? actions;

  /// Единицы по id: подписи сторон света в раскрытом списке.
  final Map<String, Unit> units;

  @override
  State<FeatureBlock> createState() => _FeatureBlockState();
}

class _FeatureBlockState extends State<FeatureBlock> {
  late var _open = widget.views.length == 1 && isConflict(widget.views.first);

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    // Пришли из объяснения выдачи: раскрываем признак с нужным наблюдением.
    if (widget.views.any((v) => EvidenceHighlight.touches(context, v))) _open = true;
  }

  @override
  Widget build(BuildContext context) {
    final s = summarize(widget.views);
    final first = widget.views.first;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _header(s, first),
        AnimatedSize(
          duration: const Duration(milliseconds: 150),
          alignment: Alignment.topCenter,
          child: _open
              ? Padding(padding: const EdgeInsets.only(left: 36, bottom: 12), child: _content())
              : const SizedBox(width: double.infinity),
        ),
      ],
    );
  }

  Widget _header(RowSummary s, FeatureValueView first) {
    return Semantics(
      button: true,
      expanded: _open,
      label: '${widget.title}: ${s.text}. ${_open ? 'Скрыть' : 'Показать'} доказательства',
      excludeSemantics: true,
      child: InkWell(
        onTap: () => setState(() => _open = !_open),
        borderRadius: Radii.s,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 52),
          child: Row(
            children: [
              Icon(featureIcon(first.featureCode, group: first.group), color: Palette.blue),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  featureTitle(widget.title),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(
                    context,
                  ).textTheme.bodyLarge!.copyWith(fontWeight: FontWeight.w500),
                ),
              ),
              const SizedBox(width: 8),
              _Trailing(summary: s),
              AnimatedRotation(
                turns: _open ? 0.5 : 0,
                duration: const Duration(milliseconds: 150),
                child: const Icon(Icons.expand_more_rounded, color: Palette.ink2),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _content() => widget.views.length == 1 ? _single(widget.views.first) : _perUnit();

  Widget _single(FeatureValueView v) {
    final parts = detailParts(plain(v.details));
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (parts.isNotEmpty && !isUnknown(v))
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(parts.join(' · '), style: Theme.of(context).textTheme.bodySmall),
          ),
        TrustLabel(view: v),
        EvidenceList(view: v),
        ?widget.actions?.call(v),
      ],
    );
  }

  Widget _perUnit() {
    final split = splitUnits(widget.views);
    final names = unitNames(widget.views, widget.units);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final v in split.shown)
          ValueLine(
            view: v,
            showUnit: true,
            label: names[v.unitId],
            actions: widget.actions?.call(v),
          ),
        if (split.collapsed.isNotEmpty)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 10),
            child: Text(
              '${split.shown.isEmpty ? 'все' : 'остальные'} '
              '${split.collapsed.first.level == 'facade' ? 'стороны' : 'зоны'}: нет',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ),
      ],
    );
  }
}

class _Trailing extends StatelessWidget {
  const _Trailing({required this.summary});

  final RowSummary summary;

  @override
  Widget build(BuildContext context) {
    final s = summary;
    final style = numeric(
      color: switch (s.kind) {
        RowKind.known => Palette.ink,
        RowKind.unknown => Palette.ink2,
        RowKind.conflict => Palette.amber,
      },
    );
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (s.kind == RowKind.conflict) ...[
          const StatusMark(MatchStatus.conflict, size: 18),
          const SizedBox(width: 6),
        ],
        if (s.stale) ...[
          const Tooltip(
            message: 'Данные могли устареть',
            triggerMode: TooltipTriggerMode.tap,
            child: Icon(Icons.schedule_rounded, size: 18, color: Palette.ink2),
          ),
          const SizedBox(width: 6),
        ],
        Text(s.text, style: style, textAlign: TextAlign.end),
        if (s.kind != RowKind.unknown && s.confidence > 0) ...[
          const SizedBox(width: 8),
          ConfidenceBar(s.confidence, width: 32),
        ],
        const SizedBox(width: 4),
      ],
    );
  }
}
