import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';

/// Быстрый ответ по полям FeatureSpec: новый признак не требует нового виджета.
/// Главный вопрос — кнопками «Да / Нет» (или вариантами), уточнения появляются после выбора:
/// сначала одно решение, потом детали — так форма не пугает пятью полями сразу.
class HotelierAnswerForm extends ConsumerStatefulWidget {
  const HotelierAnswerForm({required this.featureCode, required this.onSubmit, super.key});

  final String featureCode;
  final ValueChanged<String> onSubmit;

  @override
  ConsumerState<HotelierAnswerForm> createState() => _HotelierAnswerFormState();
}

class _HotelierAnswerFormState extends ConsumerState<HotelierAnswerForm> {
  final _values = <String, Object?>{};
  final _errors = <String>{};

  @override
  void didUpdateWidget(HotelierAnswerForm oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.featureCode != widget.featureCode) {
      _values.clear();
      _errors.clear();
    }
  }

  @override
  Widget build(BuildContext context) {
    final catalog = ref.watch(catalogProvider).asData?.value ?? [];
    for (final info in catalog) {
      if (info.spec.code == widget.featureCode) return _form(info.spec);
    }
    return const SizedBox.shrink();
  }

  Widget _form(FeatureSpec spec) {
    final primary = spec.askHotelier?.valueField ?? 'value';
    final extra = {...?spec.askHotelier?.fields?.toMap()}..remove(primary);
    final kind = spec.valueSchema.type.name;
    final chosen = _values[primary] != null;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _primary(primary, kind, spec),
        if (chosen) ...[
          for (final field in extra.entries)
            Padding(padding: const EdgeInsets.only(top: 12), child: _input(field.key, field.value)),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: _errors.isNotEmpty ? null : () => _submit(primary, extra.keys),
            icon: const Icon(Icons.check_rounded),
            label: const Text('Сохранить ответ'),
          ),
        ],
      ],
    );
  }

  void _submit(String primary, Iterable<String> extra) => widget.onSubmit(
    jsonEncode({
      'hotelier_fields': {
        for (final name in [primary, ...extra]) name: _values[name],
      },
    }),
  );

  /// Главный ответ: да/нет и варианты — кнопками в один тап, остальное — полем.
  Widget _primary(String name, String kind, FeatureSpec spec) {
    final choices = <(Object, String)>[
      if (kind == 'boolean') ...[(true, 'Да'), (false, 'Нет')],
      if (kind != 'boolean') ...[for (final v in spec.valueSchema.enumValues ?? <String>[]) (v, v)],
    ];
    if (choices.isEmpty) return _input(name, kind, label: 'Ответ');
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: [
        for (final (value, label) in choices)
          ChoiceChip(
            label: Text(label),
            selected: _values[name] == value,
            showCheckmark: false,
            labelStyle: sans(size: 15, weight: FontWeight.w600),
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
            onSelected: (on) => setState(() => _values[name] = on ? value : null),
          ),
      ],
    );
  }

  Widget _input(String name, String kind, {String? label}) {
    if (kind == 'boolean') {
      return SwitchListTile(
        contentPadding: EdgeInsets.zero,
        title: Text(_labels[name] ?? name.replaceAll('_', ' ')),
        value: _values[name] == true,
        onChanged: (v) => setState(() => _values[name] = v),
      );
    }
    return TextField(
      decoration: InputDecoration(
        labelText: label ?? _labels[name] ?? name.replaceAll('_', ' '),
        errorText: _errors.contains(name) ? 'Введите корректное число' : null,
      ),
      keyboardType: kind == 'number' || kind == 'integer'
          ? const TextInputType.numberWithOptions(decimal: true, signed: true)
          : TextInputType.text,
      onChanged: (v) => _change(name, v, kind),
    );
  }

  void _change(String name, String text, String kind) {
    setState(() {
      final value = _typed(text, kind);
      _values[name] = value;
      if (text.trim().isNotEmpty && value == null) {
        _errors.add(name);
      } else {
        _errors.remove(name);
      }
    });
  }
}

Object? _typed(String raw, String kind) {
  final text = raw.trim();
  if (text.isEmpty) return null;
  if (kind == 'integer') return int.tryParse(text);
  if (kind == 'number') {
    final value = num.tryParse(text.replaceAll(',', '.'));
    return value != null && value.isFinite ? value : null;
  }
  if (kind.startsWith('list')) {
    return text.split(',').map((v) => v.trim()).where((v) => v.isNotEmpty).toList();
  }
  return text;
}

const _labels = {
  'note': 'Комментарий, если нужно',
  'from_floor': 'С какого этажа',
  'months': 'Месяцы через запятую',
  'max_weight_kg': 'Максимальный вес, кг',
  'fee_eur': 'Доплата, евро',
  'fee_eur_per_night': 'Доплата за ночь, евро',
  'species': 'Животные через запятую',
  'distance_m': 'Расстояние, м',
  'minutes': 'Время пешком, минут',
};

String answerDisplay(String text) {
  try {
    final parsed = jsonDecode(text);
    if (parsed is Map && parsed.containsKey('hotelier_fields')) return 'Ответ отправлен из формы';
  } on FormatException {
    return text;
  }
  return text;
}
