import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';

/// «Подходят номера 501–510 (10 из 24)»: номера, где выполнены все условия запроса, которые есть у номеров.
/// Номера появляются, когда отельер указал, какие номера на какую сторону выходят.
class RoomsLine extends StatelessWidget {
  const RoomsLine({required this.rooms, super.key});

  final SearchResultRooms rooms;

  static String text(SearchResultRooms r) => r.count == 0
      ? 'Ни один из ${r.total} известных номеров не подходит целиком'
      : 'Подходят номера ${r.rooms} (${r.count} из ${r.total})';

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 4),
    child: Row(
      children: [
        Icon(
          Icons.meeting_room_outlined,
          size: 16,
          color: rooms.count == 0 ? Palette.ink3 : Palette.greenInk,
        ),
        const SizedBox(width: 6),
        Flexible(child: Text(text(rooms), style: Theme.of(context).textTheme.bodySmall)),
      ],
    ),
  );
}
