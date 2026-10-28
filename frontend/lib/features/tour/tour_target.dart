import 'package:flutter/widgets.dart';

/// Элементы, которые умеет подсвечивать гайд: id → ключ живого виджета.
/// Ключ на id один: на экране одновременно строится не больше одного элемента с этим id.
final _targets = <String, GlobalKey>{};

/// Помечает элемент интерфейса для гайда; на вёрстку не влияет.
class TourTarget extends StatelessWidget {
  const TourTarget({required this.id, required this.child, super.key, this.enabled = true});

  final String id;
  final Widget child;

  /// Из нескольких одинаковых элементов (страницы ленты) помечаем один: ключ на id единственный.
  final bool enabled;

  @override
  Widget build(BuildContext context) =>
      KeyedSubtree(key: enabled ? _targets.putIfAbsent(id, GlobalKey.new) : null, child: child);
}

/// Где элемент на экране сейчас (в координатах [ancestor]); null — элемент не построен или пуст
/// (панель без данных рисует пустое место — подсвечивать нечего).
Rect? tourTargetRect(String id, RenderObject? ancestor) {
  final box = _targets[id]?.currentContext?.findRenderObject();
  if (box is! RenderBox || !box.attached || !box.hasSize || box.size.shortestSide < 4) return null;
  return box.localToGlobal(Offset.zero, ancestor: ancestor) & box.size;
}

/// Прокрутить к элементу, если он в списке за краем экрана.
void revealTourTarget(String id) {
  final context = _targets[id]?.currentContext;
  if (context == null) return;
  Scrollable.ensureVisible(
    context,
    alignment: .25,
    duration: const Duration(milliseconds: 350),
    curve: Curves.easeOutQuart,
  );
}
