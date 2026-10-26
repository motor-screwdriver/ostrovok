/// Заголовок карточки выдачи: номер, название, звёзды, район.
library;

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';

class ResultTitle extends StatelessWidget {
  const ResultTitle({required this.hotel, required this.index, super.key});

  final HotelSummary hotel;
  final int index;

  @override
  Widget build(BuildContext context) {
    final stars = hotel.stars?.round() ?? 0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Semantics(
          header: true,
          link: true,
          child: Text(
            '$index. ${hotel.name}',
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: Theme.of(context).textTheme.titleMedium,
          ),
        ),
        const SizedBox(height: 4),
        Wrap(
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 8,
          children: [
            if (stars > 0) _Stars(stars),
            if (hotel.district != null)
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.location_on_rounded, size: 16, color: Palette.ink3),
                  const SizedBox(width: 2),
                  Text(hotel.district!, style: Theme.of(context).textTheme.bodySmall),
                ],
              ),
          ],
        ),
      ],
    );
  }
}

class _Stars extends StatelessWidget {
  const _Stars(this.count);

  final int count;

  @override
  Widget build(BuildContext context) => Semantics(
    label: '$count звезды',
    excludeSemantics: true,
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (var i = 0; i < count; i++)
          const Icon(Icons.star_rounded, size: 16, color: Palette.sunset),
      ],
    ),
  );
}
