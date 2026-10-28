import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/widgets/hotel_photo.dart';
import 'package:odin_app/widgets/net_image.dart';

/// Колонка отеля в закреплённой шапке: фото, название, звёзды и район, сколько условий он выигрывает.
/// Крестик на фото убирает отель из сравнения, не уводя со страницы.
class CompareHotelHead extends StatelessWidget {
  const CompareHotelHead({
    required this.hotel,
    required this.wins,
    required this.onRemove,
    required this.compact,
    super.key,
  });

  final HotelSummary hotel;

  /// В скольких строках у отеля лучший ответ.
  final int wins;
  final VoidCallback? onRemove;
  final bool compact;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    mainAxisSize: MainAxisSize.min,
    children: [
      Stack(
        children: [
          InkWell(
            borderRadius: Radii.s,
            onTap: () => context.go('/hotel/${hotel.id}'),
            child: AspectRatio(aspectRatio: compact ? 4 / 3 : 2, child: _photo()),
          ),
          if (onRemove != null) Positioned(top: 6, right: 6, child: _RemoveButton(onRemove!)),
        ],
      ),
      const SizedBox(height: 10),
      // имя в две строки всегда: «лучше в N» у всех колонок на одной высоте
      SizedBox(height: compact ? 36 : 40, child: _name(context)),
      const SizedBox(height: 4),
      _meta(),
      const SizedBox(height: 8),
      _Wins(wins, compact: compact),
    ],
  );

  Widget _photo() => LayoutBuilder(
    builder: (context, c) {
      final url = hotel.photoUrl;
      final hatch = HatchBox(width: c.maxWidth, height: c.maxHeight);
      return ClipRRect(
        borderRadius: Radii.s,
        child: url == null || url.isEmpty
            ? hatch
            : NetImage(
                [url],
                width: c.maxWidth,
                height: c.maxHeight,
                semanticLabel: 'Фото отеля',
                fallback: hatch,
              ),
      );
    },
  );

  Widget _name(BuildContext context) => Semantics(
    link: true,
    child: InkWell(
      onTap: () => context.go('/hotel/${hotel.id}'),
      child: Text(
        hotel.name,
        maxLines: 2,
        overflow: TextOverflow.ellipsis,
        style: sans(size: compact ? 14 : 16, weight: FontWeight.w700, height: 1.25),
      ),
    ),
  );

  Widget _meta() {
    final stars = hotel.stars?.round() ?? 0;
    return Text.rich(
      TextSpan(
        children: [
          if (stars > 0)
            TextSpan(
              text: '${'★' * stars}  ',
              style: sans(size: 12, color: Palette.sunset),
            ),
          if (hotel.district != null) TextSpan(text: hotel.district),
        ],
      ),
      maxLines: 1,
      overflow: TextOverflow.ellipsis,
      style: sans(size: 12, color: Palette.ink2),
    );
  }
}

class _RemoveButton extends StatelessWidget {
  const _RemoveButton(this.onTap);

  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Tooltip(
    message: 'Убрать из сравнения',
    child: Semantics(
      button: true,
      label: 'Убрать из сравнения',
      child: Material(
        color: Palette.surface.withValues(alpha: .92),
        shape: const CircleBorder(),
        child: InkWell(
          customBorder: const CircleBorder(),
          onTap: onTap,
          child: const SizedBox.square(
            dimension: 28,
            child: Icon(Icons.close_rounded, size: 16, color: Palette.ink),
          ),
        ),
      ),
    ),
  );
}

/// «Лучше в 4»: итог колонки одной плашкой — ради него сравнение и открывают.
class _Wins extends StatelessWidget {
  const _Wins(this.n, {required this.compact});

  final int n;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    final text = n == 0
        ? 'не лидирует'
        : compact
        ? 'лучше в $n'
        : 'лучше в ${plural(n, ('условии', 'условиях', 'условиях'))}';
    return Tooltip(
      message: 'Строк, где у отеля лучший ответ среди сравниваемых: $n',
      child: DecoratedBox(
        decoration: BoxDecoration(
          color: n == 0 ? Palette.page : Palette.greenTint,
          borderRadius: Radii.s,
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          child: Text(
            text,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: sans(
              size: 12,
              weight: FontWeight.w600,
              color: n == 0 ? Palette.ink3 : Palette.greenInk,
            ),
          ),
        ),
      ),
    );
  }
}

/// Легенда над колонкой подписей: что значит зелёная подложка ячейки.
class CompareLegend extends StatelessWidget {
  const CompareLegend({super.key});

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 4, right: 16),
    child: Row(
      children: [
        Container(
          width: 14,
          height: 14,
          decoration: const BoxDecoration(color: Palette.greenTint, borderRadius: Radii.s),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text('лучший ответ в строке', style: sans(size: 12, color: Palette.ink2)),
        ),
      ],
    ),
  );
}
