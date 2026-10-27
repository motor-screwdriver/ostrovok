import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Стороны здания и номера на них (GET /hotelier/{id}/rooms).
final roomSidesProvider = FutureProvider.family<RoomSides, String>((ref, hotelId) async {
  final r = await ref.watch(apiProvider).getHotelierApi().getRooms(hotelId: hotelId);
  return r.data!;
});

/// Вкладка «Номера»: какие номера выходят на каждую сторону здания. Номер наследует вид и тишину своего фасада,
/// вид — только с того этажа, с которого он виден; после этого поиск и сравнение показывают подходящие номера.
class RoomsFormSection extends ConsumerWidget {
  const RoomsFormSection({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => ref
      .watch(roomSidesProvider(hotelId))
      .when(
        skipLoadingOnReload: true,
        loading: () => const Skeleton(lines: 3, label: 'Загружаем стороны здания'),
        error: (e, _) =>
            ErrorView(error: e, onRetry: () => ref.invalidate(roomSidesProvider(hotelId))),
        data: (r) => r.sides.isEmpty
            ? const EmptyView(
                icon: Icons.meeting_room_outlined,
                title: 'Сторон здания нет',
                text: 'Контур здания отеля ещё не посчитан — номера привязать не к чему',
              )
            : _RoomsForm(hotelId: hotelId, sides: r.sides.toList()),
      );
}

class _RoomsForm extends ConsumerStatefulWidget {
  const _RoomsForm({required this.hotelId, required this.sides});

  final String hotelId;
  final List<RoomSidesSidesInner> sides;

  @override
  ConsumerState<_RoomsForm> createState() => _RoomsFormState();
}

class _RoomsFormState extends ConsumerState<_RoomsForm> {
  late final _fields = {
    for (final s in widget.sides) s.facadeSide: TextEditingController(text: s.rooms ?? ''),
  };
  var _busy = false;
  String? _message;

  @override
  void dispose() {
    for (final c in _fields.values) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _submit() async {
    final filled = [
      for (final s in widget.sides)
        if (_fields[s.facadeSide]!.text.trim().isNotEmpty)
          RoomsFormSidesInner(
            (b) => b
              ..facadeSide = RoomsFormSidesInnerFacadeSideEnum.valueOf(s.facadeSide)
              ..rooms = _fields[s.facadeSide]!.text.trim(),
          ),
    ];
    if (filled.isEmpty) {
      setState(() => _message = 'Заполните хотя бы одну сторону');
      return;
    }
    setState(() {
      _busy = true;
      _message = null;
    });
    try {
      await ref
          .read(apiProvider)
          .getHotelierApi()
          .submitRooms(
            hotelId: widget.hotelId,
            roomsForm: RoomsForm((b) => b.sides.addAll(filled)),
          );
      _message = 'Принято: номера создаются и через минуту появятся в поиске и сравнении';
    } on Object catch (e) {
      _message = userMessage(e);
    }
    if (mounted) setState(() => _busy = false);
  }

  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(16),
    children: [
      Panel(
        title: 'Номера по сторонам',
        icon: Icons.meeting_room_outlined,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Какие номера выходят на каждую сторону — например, «501–510, 601–612». Номер получит вид и тишину '
              'своей стороны, а вид на море — только если этаж номера не ниже того, с которого море видно.',
            ),
            for (final s in widget.sides)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: TextField(
                  controller: _fields[s.facadeSide],
                  maxLength: 500,
                  decoration: InputDecoration(
                    labelText: s.label,
                    hintText: '501–510, 601',
                    counterText: '',
                    helperText: s.roomsCount > 0 ? 'Уже есть номеров: ${s.roomsCount}' : null,
                  ),
                ),
              ),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _busy ? null : _submit,
              child: Text(_busy ? 'Сохраняем…' : 'Сохранить номера'),
            ),
            if (_message != null)
              Padding(padding: const EdgeInsets.only(top: 8), child: Text(_message!)),
          ],
        ),
      ),
    ],
  );
}
