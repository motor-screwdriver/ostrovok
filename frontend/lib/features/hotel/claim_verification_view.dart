import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:odin_app/widgets/external_link.dart';

/// A stored decision with its original claim, timestamp and independent source.
class ClaimVerificationView extends StatelessWidget {
  const ClaimVerificationView({required this.proof, super.key});

  final Map<dynamic, dynamic> proof;

  @override
  Widget build(BuildContext context) {
    final status = switch (proof['status']) {
      'confirmed' => 'Подтверждено независимым источником',
      'conflict' => 'Обнаружено противоречие',
      _ => 'Недостаточно доказательств',
    };
    final claim = proof['claim'] as Map? ?? {};
    return ExpansionTile(
      tilePadding: EdgeInsets.zero,
      title: Text(status),
      subtitle: Text('${proof['reason']}'),
      children: [
        ListTile(
          title: const Text('Заявление отельера'),
          subtitle: Text('${claim['text']}\n${claim['value']} ${claim['unit'] ?? ''}'),
        ),
        ListTile(title: const Text('Дата проверки'), subtitle: Text('${proof['checked_at']}')),
        for (final source in proof['sources'] as List? ?? []) _Source(source as Map),
        if ((proof['technical_errors'] as List? ?? []).isNotEmpty)
          ListTile(
            title: const Text('Ошибки источников'),
            subtitle: Text('${proof['technical_errors']}'),
          ),
      ],
    );
  }
}

class _Source extends StatelessWidget {
  const _Source(this.source);
  final Map<dynamic, dynamic> source;

  @override
  Widget build(BuildContext context) {
    final response = source['response'] as Map? ?? {};
    final evidence = (response['evidence'] ?? source['evidence']) as Map? ?? {};
    final url = evidence['url'];
    return Column(
      children: [
        ListTile(
          title: Text('${source['tool']}'),
          subtitle: SelectableText(const JsonEncoder.withIndent('  ').convert(source)),
        ),
        if (url is String) ExternalLink(url: url, label: 'Открыть источник'),
      ],
    );
  }
}
