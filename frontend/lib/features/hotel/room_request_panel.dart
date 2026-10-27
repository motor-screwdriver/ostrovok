import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/catalog_providers.dart';
import 'package:odin_app/features/hotel/room_request_providers.dart';
import 'package:odin_app/features/hotel/room_request_view.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/states.dart';

/// Компактный блок на экране отеля: кнопка открывает лист «Какой номер просить».
class RoomRequestPanel extends ConsumerWidget {
  const RoomRequestPanel({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) => Panel(
    title: 'Какой номер просить',
    icon: Icons.bed_rounded,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          'Сторона здания и этаж под ваши пожелания, плюс готовая просьба для ресепшена.',
          style: Theme.of(context).textTheme.bodySmall,
        ),
        const SizedBox(height: 12),
        Align(
          alignment: Alignment.centerLeft,
          child: OutlinedButton.icon(
            icon: const Icon(Icons.vpn_key_outlined, size: 18),
            label: const Text('Показать'),
            onPressed: () => showModalBottomSheet<void>(
              context: context,
              isScrollControlled: true,
              showDragHandle: true,
              backgroundColor: Palette.surface,
              constraints: const BoxConstraints(maxWidth: 640),
              builder: (_) => RoomRequestSheet(hotelId: hotelId),
            ),
          ),
        ),
      ],
    ),
  );
}

/// Лист: загружает просьбу (коды — из выдачи, если пришли оттуда) и показывает [RoomRequestView].
class RoomRequestSheet extends ConsumerWidget {
  const RoomRequestSheet({required this.hotelId, super.key});

  final String hotelId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final key = (hotelId: hotelId, codes: ref.watch(searchCodesProvider(hotelId)));
    final titles = {
      for (final f in ref.watch(catalogProvider).asData?.value ?? const <FeatureInfo>[])
        f.spec.code: f.spec.titleRu,
    };
    return SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
        child: ref
            .watch(roomRequestProvider(key))
            .when(
              loading: () => const Skeleton(lines: 4, label: 'Считаем, какой номер просить'),
              error: (e, _) =>
                  ErrorView(error: e, onRetry: () => ref.invalidate(roomRequestProvider(key))),
              data: (r) => RoomRequestView(request: r, titles: titles),
            ),
      ),
    );
  }
}
