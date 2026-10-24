import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/hotelier/hotelier_providers.dart';

const _polls = 5;
const _maxPollErrors = 3;

/// «Подтвердить / Исправить» двумя иконками. Исправление — свободным текстом, разберёт агент.
class FactActions extends ConsumerStatefulWidget {
  const FactActions({required this.hotelId, required this.view, super.key});

  final String hotelId;
  final FeatureValueView view;

  @override
  ConsumerState<FactActions> createState() => _FactActionsState();
}

class _FactActionsState extends ConsumerState<FactActions> {
  var _busy = false;

  Future<void> _edit() async {
    final text = await askCorrection(context);
    if (text != null && text.trim().isNotEmpty) await _send(FactReviewActionEnum.correct, text);
  }

  Future<void> _send(FactReviewActionEnum action, [String? text]) async {
    final messenger = ScaffoldMessenger.of(context);
    final container = ProviderScope.containerOf(context);
    final interval = ref.read(pollIntervalProvider);
    final v = widget.view;
    setState(() => _busy = true);
    try {
      await _call(action, text);
      messenger.showSnackBar(const SnackBar(content: Text('Спасибо, пересчитываем')));
      await _pollFacts(container, widget.hotelId, v, interval);
    } on Object catch (e) {
      messenger.showSnackBar(SnackBar(content: Text(userMessage(e))));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _call(FactReviewActionEnum action, String? text) {
    final v = widget.view;
    return ref
        .read(apiProvider)
        .getHotelierApi()
        .reviewFact(
          hotelId: widget.hotelId,
          featureCode: v.featureCode,
          factReview: FactReview(
            (b) => b
              ..action = action
              ..unitId = v.unitId
              ..expectedVersion = v.version
              ..text = action == FactReviewActionEnum.correct ? text?.trim() : null,
          ),
        );
  }

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      IconButton(
        tooltip: 'Подтвердить',
        icon: const Icon(Icons.check_rounded),
        onPressed: _busy ? null : () => _send(FactReviewActionEnum.confirm),
      ),
      IconButton(
        tooltip: 'Исправить',
        icon: const Icon(Icons.edit_rounded),
        onPressed: _busy ? null : _edit,
      ),
    ],
  );
}

/// Пересчёт идёт в фоне: обновляем факты каждые несколько секунд, пока не сменится версия.
Future<void> _pollFacts(
  ProviderContainer container,
  String hotelId,
  FeatureValueView before,
  Duration interval,
) async {
  var errors = 0;
  for (var i = 0; i < _polls; i++) {
    await Future<void>.delayed(interval);
    container.invalidate(factsProvider(hotelId));
    try {
      final list = await container.read(factsProvider(hotelId).future);
      final changed = list.any(
        (f) =>
            f.unitId == before.unitId &&
            f.featureCode == before.featureCode &&
            f.version != before.version,
      );
      if (changed) return;
    } on Object {
      // Сбой одного опроса не прекращает ожидание: следующая попытка через interval.
      if (++errors >= _maxPollErrors) return;
    }
  }
}

/// Поле «Как на самом деле?»: шторка на узком экране, диалог на широком.
Future<String?> askCorrection(BuildContext context) {
  if (MediaQuery.sizeOf(context).width >= 720) {
    return showDialog<String>(
      context: context,
      builder: (_) => const Dialog(
        backgroundColor: Palette.surface,
        shape: RoundedRectangleBorder(borderRadius: Radii.l),
        child: SizedBox(width: 440, child: _CorrectionForm()),
      ),
    );
  }
  return showModalBottomSheet<String>(
    context: context,
    isScrollControlled: true,
    builder: (_) => const _CorrectionForm(),
  );
}

class _CorrectionForm extends StatefulWidget {
  const _CorrectionForm();

  @override
  State<_CorrectionForm> createState() => _CorrectionFormState();
}

class _CorrectionFormState extends State<_CorrectionForm> {
  final _controller = TextEditingController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Padding(
    padding: EdgeInsets.fromLTRB(16, 16, 16, 16 + MediaQuery.viewInsetsOf(context).bottom),
    child: ListenableBuilder(
      listenable: _controller,
      builder: (context, _) => Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextField(
            controller: _controller,
            autofocus: true,
            minLines: 1,
            maxLines: 3,
            decoration: const InputDecoration(hintText: 'Как на самом деле?'),
          ),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: _controller.text.trim().isEmpty
                ? null
                : () => Navigator.of(context).pop(_controller.text),
            child: const Text('Отправить'),
          ),
        ],
      ),
    ),
  );
}
