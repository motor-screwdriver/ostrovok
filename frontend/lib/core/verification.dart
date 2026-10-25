import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/core/details.dart';

bool isAttested(FeatureValueView view) =>
    plain(view.details)['verification_status'] == 'hotelier_attested';

String trustLabel(String status, Map<String, Object?> details) {
  if (status == 'conflict') return 'Есть противоречие';
  return switch (details['verification_status']) {
    'hotelier_attested' => 'Подтверждено отельером',
    'independently_verified' => 'Проверено',
    'conflict' => 'Есть противоречие',
    _ => status == 'known' ? 'Проверено' : 'Нет данных',
  };
}

class TrustLabel extends StatelessWidget {
  const TrustLabel({required this.view, super.key});
  final FeatureValueView view;

  @override
  Widget build(BuildContext context) => Text(
    trustLabel(view.status.name, plain(view.details)),
    style: Theme.of(context).textTheme.bodySmall,
  );
}
