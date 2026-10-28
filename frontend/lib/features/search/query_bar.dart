import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/search/example_chips.dart';
import 'package:odin_app/features/search/search_providers.dart';
import 'package:odin_app/features/search/trip_dates.dart';
import 'package:odin_app/features/tour/tour_target.dart';

/// Поле запроса, кнопка «Найти» и чипы-примеры.
/// [band] — зелёная полоса поиска на широком экране; иначе плавающая панель над картой.
class QueryBar extends ConsumerStatefulWidget {
  const QueryBar({super.key, this.band = true});

  final bool band;

  @override
  ConsumerState<QueryBar> createState() => _QueryBarState();
}

class _QueryBarState extends ConsumerState<QueryBar> {
  late final _controller = TextEditingController(
    text: ref.read(queryDisplayProvider) ?? ref.read(queryProvider),
  );

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _submit([String? text]) {
    if (text != null) _controller.text = text;
    final query = _controller.text.trim();
    ref.read(queryDisplayProvider.notifier).text = query;
    ref.read(queryProvider.notifier).submit(query);
    FocusScope.of(context).unfocus();
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(queryProvider, (_, q) {
      if (q != _controller.text) _controller.text = q ?? ''; // null — сброс на главную (логотип)
    });
    ref.listen(queryDisplayProvider, (_, q) {
      if (q != null && q != _controller.text) _controller.text = q;
    });
    final content = Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        TourTarget(id: 'search', child: _field()),
        // на телефоне примеры — только до первого поиска: дальше они спорят с картой и выдачей за место
        if (widget.band || ref.watch(queryProvider) == null) ...[
          const SizedBox(height: 10),
          ExampleChips(onPick: _submit, scroll: !widget.band, onBand: widget.band),
        ],
      ],
    );
    return widget.band ? _band(content) : _floating(content);
  }

  /// Единственный градиент приложения: брендовая полоса «мохито», оторванная от карты тенью.
  Widget _band(Widget content) => DecoratedBox(
    decoration: const BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [Palette.green, Color(0xFF7ED957)],
      ),
      boxShadow: softShadow,
    ),
    child: Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 1200),
        child: Padding(padding: const EdgeInsets.fromLTRB(24, 20, 24, 20), child: content),
      ),
    ),
  );

  /// Плавающая панель над картой (узкий экран).
  Widget _floating(Widget content) => Padding(
    padding: const EdgeInsets.all(12),
    child: DecoratedBox(
      decoration: const BoxDecoration(
        color: Palette.surface,
        borderRadius: Radii.m,
        boxShadow: [BoxShadow(color: Color(0x1F000000), blurRadius: 12, offset: Offset(0, 2))],
      ),
      child: Padding(padding: const EdgeInsets.all(8), child: content),
    ),
  );

  /// Узкий экран: даты — иконка внутри поля, а не третья кнопка в ряд (меньше целей на одной строке).
  Widget _field() {
    final h = widget.band ? 52.0 : 48.0;
    return Row(
      children: [
        Expanded(child: _input(h)),
        if (widget.band) ...[const SizedBox(width: 8), TripDatesButton(height: h)],
        const SizedBox(width: 8),
        SizedBox(
          height: h,
          child: FilledButton(onPressed: _submit, child: const Text('Найти')),
        ),
      ],
    );
  }

  Widget _input(double h) {
    const none = OutlineInputBorder(borderRadius: Radii.m, borderSide: BorderSide.none);
    final flat = widget.band ? none : null;
    return SizedBox(
      height: h,
      child: Semantics(
        textField: true,
        label: 'Опишите отель своими словами',
        child: TextField(
          controller: _controller,
          maxLength: 500,
          textInputAction: TextInputAction.search,
          onSubmitted: (_) => _submit(),
          decoration: InputDecoration(
            hintText: widget.band ? 'Опишите отель своими словами' : 'Тишина, море, с собакой…',
            counterText: '',
            prefixIcon: const Icon(Icons.search_rounded, color: Palette.ink3, size: 24),
            suffixIcon: widget.band ? null : TripDatesButton(height: h, compact: true),
            contentPadding: EdgeInsets.zero,
            border: flat,
            enabledBorder: flat,
          ),
        ),
      ),
    );
  }
}
