/// «Что стоит знать»: честные предупреждения об отеле, даже если гость о них не спрашивал.
library;

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/features/hotel/hotel_screen.dart';
import 'package:odin_app/widgets/panel.dart';

/// Делит значения отеля на предупреждения и остальное: внимание — то, что известно
/// и помечено в каталоге `attention: true`. Из обычных групп убираем, чтобы не дублировать.
(List<FeatureValueView>, List<FeatureValueView>) splitAttention(
  List<FeatureValueView> features,
  Iterable<FeatureInfo> catalog,
) {
  final attention = {
    for (final f in catalog)
      if (f.spec.attention ?? false) f.spec.code,
  };
  final known = <FeatureValueView>[];
  final rest = <FeatureValueView>[];
  for (final f in features) {
    (attention.contains(f.featureCode) && !isUnknown(f) ? known : rest).add(f);
  }
  return (known, rest);
}

/// Панель предупреждений сверху остальных групп: дискомфорт виден до достоинств.
class AttentionPanel extends StatelessWidget {
  const AttentionPanel({required this.features, super.key});

  final List<FeatureValueView> features;

  @override
  Widget build(BuildContext context) {
    if (features.isEmpty) return const SizedBox.shrink();
    return Panel(
      title: 'Что стоит знать',
      icon: Icons.privacy_tip_outlined,
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 4),
      child: Column(
        children: [
          for (final (i, b) in blocks(features).indexed) ...[
            if (i > 0) const Divider(height: 1),
            b,
          ],
        ],
      ),
    );
  }
}
