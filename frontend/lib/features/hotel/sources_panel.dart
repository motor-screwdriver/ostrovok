import 'dart:async';

import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/details.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/core/labels.dart';
import 'package:url_launcher/url_launcher.dart';

/// Источники, по которым сведена карточка отеля: свёрнуты внизу экрана, внутри — по строке на источник.
class SourcesPanel extends StatelessWidget {
  const SourcesPanel({required this.sources, super.key});

  final List<BuiltMap<String, JsonObject?>> sources;

  @override
  Widget build(BuildContext context) {
    if (sources.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: DecoratedBox(
        decoration: const BoxDecoration(color: Palette.surface, borderRadius: Radii.m),
        child: Theme(
          data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
          child: ExpansionTile(
            leading: const Icon(Icons.hub_rounded, color: Palette.blue),
            title: Text(
              'Источники · ${sources.length}',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            shape: const RoundedRectangleBorder(borderRadius: Radii.m),
            collapsedShape: const RoundedRectangleBorder(borderRadius: Radii.m),
            childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
            children: [for (final s in sources) _SourceRow(source: plain(s))],
          ),
        ),
      ),
    );
  }
}

class _SourceRow extends StatelessWidget {
  const _SourceRow({required this.source});

  final Map<String, Object?> source;

  String? get _url {
    final raw = source['raw'];
    final site = raw is Map ? raw['website'] : null;
    return site is String && Uri.tryParse(site)?.hasScheme == true ? site : null;
  }

  Widget _title() => Text.rich(
    TextSpan(
      children: [
        TextSpan(
          text: sourceLabel('${source['source']}'),
          style: sans(size: 14, weight: FontWeight.w700),
        ),
        TextSpan(
          text: '  ${source['name'] ?? ''}',
          style: sans(size: 13, color: Palette.ink2),
        ),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) {
    final score = source['match_score'];
    final url = _url;
    return ConstrainedBox(
      constraints: const BoxConstraints(minHeight: 44),
      child: Row(
        children: [
          const Icon(Icons.storage_rounded, size: 20, color: Palette.ink2),
          const SizedBox(width: 12),
          Expanded(child: _title()),
          if (score is num)
            Tooltip(
              message: 'Совпадение с отелем',
              triggerMode: TooltipTriggerMode.tap,
              child: Text(confidencePercent(score), style: numeric(size: 13, color: Palette.ink2)),
            ),
          if (url != null)
            IconButton(
              tooltip: 'Открыть сайт',
              icon: const Icon(Icons.open_in_new_rounded, size: 20),
              color: Palette.blue,
              visualDensity: VisualDensity.compact,
              onPressed: () =>
                  unawaited(launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication)),
            ),
        ],
      ),
    );
  }
}
