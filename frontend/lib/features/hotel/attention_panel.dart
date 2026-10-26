/// «Что стоит знать»: честные предупреждения об отеле, даже если гость о них не спрашивал.
library;

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/hotel/feature_summary.dart';
import 'package:odin_app/features/hotel/hotel_screen.dart';
import 'package:odin_app/widgets/panel.dart';

/// Делит значения отеля на предупреждения и остальное: предупреждение — то, что известно,
/// помечено в каталоге `attention: true` и не проходит планку комфорта. Из обычных групп
/// убираем, чтобы не дублировать; спокойные значения («0 строек») остаются в своей группе.
(List<FeatureValueView>, List<FeatureValueView>) splitAttention(
  List<FeatureValueView> features,
  Iterable<FeatureInfo> catalog,
) {
  final attention = {
    for (final f in catalog)
      if (f.spec.attention ?? false) f.spec.code: f,
  };
  final known = <FeatureValueView>[];
  final rest = <FeatureValueView>[];
  for (final f in features) {
    final info = attention[f.featureCode];
    final warn = info != null && !isUnknown(f) && noticeable(f, info);
    (warn ? known : rest).add(f);
  }
  return (known, rest);
}

/// Заметно = значение не проходит планку комфорта каталога (default_op/default_value) —
/// та же планка, по которой работает поиск и предупреждения в выдаче.
bool noticeable(FeatureValueView f, FeatureInfo info) {
  final op = info.spec.query?.defaultOp;
  final want = info.spec.query?.defaultValue;
  if (op == null || want == null) return true; // без планки в каталоге внимание показываем как есть
  final threshold = want.anyOf.values.values.cast<Object?>().firstWhere(
    (v) => v != null,
    orElse: () => null,
  );
  return calmValue(op, threshold, f.value?.value) == false;
}

/// Зеркало backend domain/scoring.compare: true/false — комфорт/нет, null — несравнимо (не предупреждение).
bool? calmValue(FeatureSpecQueryDefaultOpEnum op, Object? want, Object? actual) {
  final same = _same(want, actual);
  if (op == FeatureSpecQueryDefaultOpEnum.eq) return same;
  if (op == FeatureSpecQueryDefaultOpEnum.neq) return same == null ? null : !same;
  // ponytail: числовой actual в `in` не встречается в каталоге
  if (op == FeatureSpecQueryDefaultOpEnum.in_) return actual is String ? same : null;
  if (want is! num || actual is! num) return null;
  return op == FeatureSpecQueryDefaultOpEnum.lte ? actual <= want : actual >= want;
}

bool? _same(Object? a, Object? b) {
  if (a is bool || b is bool) return a is bool && b is bool ? a == b : null;
  if (a is num && b is num) return a == b; // int/double не различаем, как бэкенд
  if (a is String && b is String) return a.toLowerCase() == b.toLowerCase();
  return null;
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
