import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/catalog/feature_catalog.dart';
import 'package:odin_app/features/catalog/feature_progress_panel.dart';
import 'package:odin_app/features/hotelier/mini_chip.dart';

/// Новый признак: описание словами -> прогресс расчёта по отелям и покрытие. Ниже — «Уже есть».
class NewFeatureScreen extends ConsumerStatefulWidget {
  const NewFeatureScreen({super.key, this.requestId, this.initialText});

  final String? requestId;
  final String? initialText;

  @override
  ConsumerState<NewFeatureScreen> createState() => _NewFeatureScreenState();
}

class _NewFeatureScreenState extends ConsumerState<NewFeatureScreen> {
  late final _controller = TextEditingController(text: widget.initialText);

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final flow = ref.watch(newFeatureFlowProvider);
    final id = activeRequestId(widget.requestId, flow);
    return Align(
      alignment: Alignment.topCenter,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 760),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            ..._intro(context),
            _form(flow),
            if (flow is AsyncError) ...[
              const SizedBox(height: 8),
              Text(userMessage(flow!.error!), style: sans(color: Palette.red)),
            ],
            if (flow?.asData?.value.reused ?? false) ...[
              const SizedBox(height: 12),
              const Align(
                alignment: Alignment.centerLeft,
                child: MiniChip(
                  icon: Icons.check_circle_rounded,
                  text: 'Такой признак уже есть',
                  ink: Palette.greenInk,
                  background: Palette.greenTint,
                ),
              ),
            ],
            if (id != null) ...[const SizedBox(height: 16), FeatureProgressPanel(requestId: id)],
            const SizedBox(height: 24),
            const FeatureCatalog(),
          ],
        ),
      ),
    );
  }

  List<Widget> _intro(BuildContext context) => [
    Semantics(
      header: true,
      child: Text('Новый признак', style: Theme.of(context).textTheme.headlineSmall),
    ),
    const SizedBox(height: 4),
    Text(
      'Нет нужного условия в поиске? Опишите его, агент найдёт данные и посчитает для всех отелей. Потом ищите по нему.',
      style: Theme.of(context).textTheme.bodySmall,
    ),
    const SizedBox(height: 16),
  ];

  Widget _form(AsyncValue<NewFeatureAccepted>? flow) {
    final text = _controller.text.trim();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Semantics(
          textField: true,
          label: 'Описание нового признака',
          child: TextField(
            controller: _controller,
            minLines: 3,
            maxLines: 6,
            maxLength: 300,
            decoration: const InputDecoration(
              hintText: 'Например: рядом зарядка для электромобиля',
              counterText: '',
            ),
            onChanged: (_) => setState(() {}),
          ),
        ),
        const SizedBox(height: 12),
        FilledButton.icon(
          onPressed: text.length < 3 || flow is AsyncLoading
              ? null
              : () => ref.read(newFeatureFlowProvider.notifier).submit(text),
          icon: const Icon(Icons.add_rounded),
          label: const Text('Создать'),
        ),
      ],
    );
  }
}
