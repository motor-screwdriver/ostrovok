import 'package:flutter/widgets.dart';
import 'package:odin_api/odin_api.dart';

/// Наблюдения, к которым пришли из объяснения выдачи (`?obs=id,id`): блоки с ними раскрыты,
/// сами доказательства подсвечены.
class EvidenceHighlight extends InheritedWidget {
  const EvidenceHighlight({required this.ids, required super.child, super.key});

  final Set<String> ids;

  static Set<String> of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<EvidenceHighlight>()?.ids ?? const {};

  /// Есть ли среди доказательств значения подсвеченные.
  static bool touches(BuildContext context, FeatureValueView v) {
    final ids = of(context);
    return ids.isNotEmpty &&
        (v.observationIds.any(ids.contains) || v.observations.any((o) => ids.contains(o.id)));
  }

  @override
  bool updateShouldNotify(EvidenceHighlight old) => old.ids != ids;
}

/// Разбор параметра маршрута `obs`.
Set<String> parseObs(String? raw) => (raw ?? '').split(',').where((s) => s.isNotEmpty).toSet();
