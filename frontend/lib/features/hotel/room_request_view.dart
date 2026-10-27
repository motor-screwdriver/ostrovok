import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/labels.dart';

const _langs = [('en', 'EN'), ('es', 'ES'), ('ru', 'RU')];

/// Окна на сторону света и этаж, не ниже которого просить номер; null — стороны нет.
String? requestHeadline(RoomRequest r) {
  final side = r.side;
  if (!r.available || side == null) return null;
  final floor = r.minFloor;
  final base = 'Окна на ${sideLabel(side.name)}';
  return floor != null && floor > 0 ? '$base, не ниже $floor-го этажа' : base;
}

/// Содержимое листа: сторона и этаж, пожелания, чего нет, текст просьбы на трёх языках.
class RoomRequestView extends StatefulWidget {
  const RoomRequestView({required this.request, super.key, this.titles = const {}});

  final RoomRequest request;

  /// Названия признаков по кодам (для `missing`); без названия показываем код.
  final Map<String, String> titles;

  @override
  State<RoomRequestView> createState() => _RoomRequestViewState();
}

class _RoomRequestViewState extends State<RoomRequestView> {
  var _lang = 'en';
  var _copied = false;

  @override
  Widget build(BuildContext context) {
    final r = widget.request;
    final head = requestHeadline(r);
    if (head == null) return const _Unavailable();
    final theme = Theme.of(context).textTheme;
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(header: true, child: Text(head, style: theme.titleMedium)),
        if (r.wishes.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text('Исходя из пожеланий', style: theme.labelSmall),
          const SizedBox(height: 6),
          for (final w in r.wishes) _Wish(text: _wish(w), icon: Icons.check_circle_rounded),
        ],
        if (r.missing.isNotEmpty) ...[
          const SizedBox(height: 12),
          Text(
            'С этой стороны не подтверждено: ${r.missing.map(_title).join(', ')}',
            style: sans(size: 13, color: Palette.amber),
          ),
        ],
        const SizedBox(height: 16),
        _langSwitch(),
        const SizedBox(height: 12),
        _text(r.texts[_lang] ?? ''),
        const SizedBox(height: 12),
        _copy(r.texts[_lang] ?? ''),
      ],
    );
  }

  String _title(String code) => widget.titles[code] ?? code;

  String _wish(RoomRequestWishesInner w) {
    final f = w.fromFloor;
    return f != null && f > 0 ? '${w.title} · с $f-го этажа' : w.title;
  }

  Widget _langSwitch() => SegmentedButton<String>(
    showSelectedIcon: false,
    segments: [for (final (code, label) in _langs) ButtonSegment(value: code, label: Text(label))],
    selected: {_lang},
    onSelectionChanged: (s) => setState(() {
      _lang = s.first;
      _copied = false;
    }),
  );

  Widget _text(String text) => DecoratedBox(
    decoration: const BoxDecoration(color: Palette.page, borderRadius: Radii.m),
    child: Padding(
      padding: const EdgeInsets.all(14),
      child: SelectableText(text, style: sans()),
    ),
  );

  Widget _copy(String text) => Align(
    alignment: Alignment.centerLeft,
    child: FilledButton.icon(
      icon: Icon(_copied ? Icons.check_rounded : Icons.copy_rounded, size: 18),
      label: Text(_copied ? 'Скопировано' : 'Скопировать'),
      onPressed: text.isEmpty
          ? null
          : () async {
              await Clipboard.setData(ClipboardData(text: text));
              if (mounted) setState(() => _copied = true);
            },
    ),
  );
}

class _Wish extends StatelessWidget {
  const _Wish({required this.text, required this.icon});

  final String text;
  final IconData icon;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 3),
    child: Row(
      children: [
        Icon(icon, size: 18, color: Palette.greenInk),
        const SizedBox(width: 8),
        Expanded(child: Text(text, style: sans())),
      ],
    ),
  );
}

class _Unavailable extends StatelessWidget {
  const _Unavailable();

  @override
  Widget build(BuildContext context) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      const Icon(Icons.info_outline_rounded, color: Palette.ink3),
      const SizedBox(width: 12),
      Expanded(
        child: Text(
          'Данные пока не подтверждают ни одну сторону здания под эти пожелания, '
          'поэтому назвать, какой номер просить, мы не можем. Уточните это у отеля напрямую.',
          style: sans(color: Palette.ink2),
        ),
      ),
    ],
  );
}
