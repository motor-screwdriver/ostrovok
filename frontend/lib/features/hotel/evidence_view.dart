import 'dart:async';

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/icons.dart';
import 'package:odin_app/core/labels.dart';
import 'package:odin_app/features/hotel/claim_verification_view.dart';
import 'package:odin_app/features/hotel/evidence_highlight.dart';
import 'package:odin_app/widgets/confidence_bar.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:url_launcher/url_launcher.dart';

/// Доказательство одного наблюдения: источник, метод, дата, уверенность, цитата, параметры, ссылка.
class EvidenceView extends StatefulWidget {
  const EvidenceView({required this.observation, super.key});

  final Observation observation;

  @override
  State<EvidenceView> createState() => _EvidenceViewState();
}

class _EvidenceViewState extends State<EvidenceView> {
  var _params = false;
  var _scrolled = false;

  bool get _marked => EvidenceHighlight.of(context).contains(widget.observation.id);

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    // Подсвеченное доказательство прокручиваем в видимую область один раз.
    if (_marked && !_scrolled) {
      _scrolled = true;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) Scrollable.ensureVisible(context, alignment: 0.3);
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final o = widget.observation;
    final ev = o.evidence.isMap ? o.evidence.asMap.cast<String, Object?>() : <String, Object?>{};
    final quote = ev['quote'];
    // инструменты пишут параметры плоско в корень evidence; старые записи — вложенно в params
    final params = {
      for (final e in ev.entries)
        if (!const {'url', 'quote', 'verification', 'params', 'route_geometry'}.contains(e.key))
          e.key: e.value,
      if (ev['params'] is Map)
        for (final e in (ev['params']! as Map).entries) e.key.toString(): e.value,
    };
    return Semantics(
      container: true,
      label: 'Доказательство: ${sourceLabel(o.source_)}, ${methodLabel(o.method.name)}',
      child: AccentBox(
        color: _marked ? Palette.blueTint : Palette.page,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _meta(o, ev['url']),
            if (sourceCheck(o.source_) case final check?) ...[
              const SizedBox(height: 4),
              Text(check, style: sans(size: 13, color: Palette.ink2)),
            ],
            if (quote is String && quote.isNotEmpty) ...[
              const SizedBox(height: 4),
              Text('«$quote»', style: Theme.of(context).textTheme.bodyMedium),
            ],
            if (ev['verification'] is Map) ClaimVerificationView(proof: ev['verification']! as Map),
            if (params.isNotEmpty) ..._paramsBlock(params),
          ],
        ),
      ),
    );
  }

  Widget _meta(Observation o, Object? url) => Row(
    children: [
      Tooltip(
        message: methodLabel(o.method.name),
        triggerMode: TooltipTriggerMode.tap,
        child: Icon(methodIcon(o.method.name), size: 18, color: Palette.ink2),
      ),
      const SizedBox(width: 8),
      Expanded(
        child: Text.rich(
          TextSpan(
            children: [
              TextSpan(
                text: sourceLabel(o.source_),
                style: sans(size: 14, weight: FontWeight.w700),
              ),
              TextSpan(
                text: ' · ${formatDate(o.observedAt)}',
                style: sans(size: 13, color: Palette.ink2),
              ),
            ],
          ),
        ),
      ),
      const SizedBox(width: 8),
      ConfidenceBar(o.confidence),
      if (url is String && url.isNotEmpty)
        IconButton(
          tooltip: 'Открыть источник',
          icon: const Icon(Icons.open_in_new_rounded, size: 20),
          color: Palette.blue,
          visualDensity: VisualDensity.compact,
          onPressed: () {
            final uri = Uri.tryParse(url);
            if (uri != null) unawaited(launchUrl(uri, mode: LaunchMode.externalApplication));
          },
        ),
    ],
  );

  List<Widget> _paramsBlock(Map<dynamic, dynamic> params) => [
    Align(
      alignment: Alignment.centerLeft,
      child: TextButton(
        style: TextButton.styleFrom(
          minimumSize: const Size(0, 36),
          padding: const EdgeInsets.symmetric(horizontal: 4),
        ),
        onPressed: () => setState(() => _params = !_params),
        child: Text('Параметры расчёта', style: sans(size: 13, color: Palette.blue)),
      ),
    ),
    if (_params)
      Table(
        columnWidths: const {0: FlexColumnWidth(), 1: IntrinsicColumnWidth()},
        children: [
          for (final e in params.entries)
            TableRow(
              children: [
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 2),
                  child: Text('${e.key}', style: sans(size: 13, color: Palette.ink2)),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 2),
                  child: Text(_show(e.value), style: numeric(size: 13), textAlign: TextAlign.end),
                ),
              ],
            ),
        ],
      ),
  ];

  static String _show(Object? v) => v is num ? formatNumber(v) : '$v';
}

/// Все наблюдения значения; при конфликте сверху — одна строка расхождения.
class EvidenceList extends StatelessWidget {
  const EvidenceList({required this.view, super.key});

  final FeatureValueView view;

  @override
  Widget build(BuildContext context) {
    final conflict = view.conflict;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (conflict != null)
          _ConflictLine(conflict: conflict, unit: view.valueUnit, code: view.featureCode),
        if (view.observations.isEmpty && conflict == null)
          Text('Доказательств нет', style: sans(size: 13, color: Palette.ink2)),
        for (final o in view.observations) ...[
          EvidenceView(observation: o),
          const SizedBox(height: 8),
        ],
      ],
    );
  }
}

class _ConflictLine extends StatelessWidget {
  const _ConflictLine({required this.conflict, required this.unit, this.code});

  final Conflict conflict;
  final String? unit;
  final String? code;

  @override
  Widget build(BuildContext context) {
    final values = conflict.values
        .map((v) => '${sourceLabel(v.source_)} ${formatValue(v.value, unit: unit, code: code)}')
        .join(' · ');
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.priority_high_rounded, size: 18, color: Palette.amber),
          const SizedBox(width: 6),
          Expanded(
            child: Text(
              conflict.values.map((v) => v.value).toSet().length == 1
                  ? 'Условия характеристики расходятся. Смотрите независимую проверку ниже.'
                  : 'Источники расходятся: $values',
              style: sans(size: 14, weight: FontWeight.w500, color: Palette.amber),
            ),
          ),
        ],
      ),
    );
  }
}
