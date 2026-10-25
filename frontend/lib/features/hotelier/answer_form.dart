import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';

/// Поля берутся из FeatureSpec: новый признак не требует нового виджета.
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
    final fields = {...?spec.askHotelier?.fields?.toMap(), primary: spec.valueSchema.type.name};
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final field in fields.entries)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: _field(field.key, field.value, primary, spec),
          ),
        OutlinedButton(
          onPressed: _values[primary] == null || _errors.isNotEmpty
              ? null
              : () => widget.onSubmit(
                  jsonEncode({
                    'hotelier_fields': {for (final name in fields.keys) name: _values[name]},
                  }),
                ),
          child: const Text('Сохранить ответ из формы'),
        ),
        const SizedBox(height: 12),
        const Text('Или ответьте своими словами:'),
        const SizedBox(height: 8),
      ],
    );
  }

  Widget _field(String name, String kind, String primary, FeatureSpec spec) {
    final label = name == primary ? 'Ответ' : (_labels[name] ?? name.replaceAll('_', ' '));
    if (kind == 'boolean') {
      return DropdownButtonFormField<String>(
        decoration: InputDecoration(labelText: label),
        items: const [
          DropdownMenuItem(value: 'yes', child: Text('Да')),
          DropdownMenuItem(value: 'no', child: Text('Нет')),
        ],
        onChanged: (v) => setState(() => _values[name] = v == null ? null : v == 'yes'),
      );
    }
    final choices = spec.valueSchema.enumValues;
    if (name == primary && choices != null && choices.isNotEmpty) {
      return DropdownButtonFormField<String>(
        decoration: InputDecoration(labelText: label),
        items: [for (final v in choices) DropdownMenuItem(value: v, child: Text(v))],
        onChanged: (v) => setState(() => _values[name] = v),
      );
    }
    return TextField(
      decoration: InputDecoration(
        labelText: label,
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
  'note': 'Комментарий',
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
