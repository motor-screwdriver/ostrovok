import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/reel_actions.dart';
import 'package:odin_app/features/reels/reel_caption.dart';
import 'package:odin_app/features/reels/reel_media.dart';
import 'package:odin_app/features/tour/tour_target.dart';

/// Один рилс по образцу YouTube Shorts. Узкий экран — кадр на весь экран, действия поверх
/// справа, подпись снизу. Широкий — плеер 9:16 по центру с круглыми углами, действия справа
/// от плеера на тёмном фоне: кадр не растягивается на монитор и не режется пополам.
class ReelPage extends StatelessWidget {
  const ReelPage({
    required this.reel,
    required this.index,
    required this.total,
    required this.active,
    required this.tour,
    required this.showUnit,
    required this.onOpenDetails,
    required this.liked,
    required this.onLike,
    required this.onDoubleLike,
    required this.onComment,
    required this.onShare,
    super.key,
  });

  final Reel reel;

  /// Позиция в ленте, с единицы.
  final int index;
  final int total;

  /// Страница видна: у видимого рилса играет видео и показана панель действий.
  final bool active;

  /// Эту страницу подсвечивает гайд: в «бесконечной» ленте один отель построен на нескольких страницах.
  final bool tour;

  /// Подписывать плашки юнитом («западный фасад, с 5-го этажа»), когда запрос с этажом/стороной.
  final bool showUnit;

  /// Нажатие на название отеля: справка по запросу (панель на вебе, шторка на мобилке).
  final VoidCallback onOpenDetails;

  /// Лайк: кнопка сердца переключает, двойной тап по медиа — только ставит. Пока без бекенда.
  final bool liked;
  final VoidCallback onLike;
  final VoidCallback onDoubleLike;

  /// «Спросить» открывает окно агента по отелю; шеринг — ключевое действие ленты.
  final VoidCallback onComment;
  final VoidCallback onShare;

  @override
  Widget build(BuildContext context) {
    final framed = MediaQuery.sizeOf(context).width >= shortsFramed;
    return Semantics(
      label: 'Отель $index из $total: ${reel.hotel.name}',
      child: framed ? _framed() : _player(overlayActions: true),
    );
  }

  Widget _actions({required bool framed}) => TourTarget(
    id: 'reel_actions',
    enabled: tour,
    child: ReelActions(
      hotelId: reel.hotel.id,
      liked: liked,
      onLike: onLike,
      onAsk: onComment,
      onShare: onShare,
      framed: framed,
    ),
  );

  /// Плеер 9:16 по центру, действия справа снизу — как Shorts на компьютере.
  Widget _framed() => Padding(
    padding: const EdgeInsets.symmetric(vertical: 16),
    child: Row(
      mainAxisAlignment: MainAxisAlignment.center,
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        const SizedBox(width: 72), // зеркально колонке действий: плеер ровно по центру
        AspectRatio(
          aspectRatio: 9 / 16,
          child: ClipRRect(borderRadius: Radii.l, child: _player(overlayActions: false)),
        ),
        SizedBox(
          width: 72,
          child: AnimatedOpacity(
            opacity: active ? 1 : 0,
            duration: const Duration(milliseconds: 200),
            child: _actions(framed: true),
          ),
        ),
      ],
    ),
  );

  Widget _player({required bool overlayActions}) => Stack(
    fit: StackFit.expand,
    children: [
      ReelMedia(
        videoUrl: reel.videoUrl,
        photos: reel.photos,
        active: active,
        onDoubleTapLike: onDoubleLike,
        topInset: overlayActions ? 64 : 12,
      ),
      const _Scrim(),
      Positioned(
        left: 0,
        right: 0,
        bottom: 0,
        child: SafeArea(
          top: false,
          // справа место под колонку действий: текст под кнопки не заворачиваем
          minimum: EdgeInsets.fromLTRB(16, 0, overlayActions ? 76 : 16, 16),
          child: TourTarget(
            id: 'reel_caption',
            enabled: tour,
            child: ReelCaption(reel: reel, showUnit: showUnit, onOpenDetails: onOpenDetails),
          ),
        ),
      ),
      if (overlayActions && active)
        Positioned(right: 8, bottom: 16, child: SafeArea(child: _actions(framed: false))),
    ],
  );
}

/// Затемнение снизу: белый текст на фото читается — приём шортсов, не декорация.
/// IgnorePointer обязателен: DecoratedBox перехватывает тапы и свайпы у медиа под ним.
class _Scrim extends StatelessWidget {
  const _Scrim();

  @override
  Widget build(BuildContext context) => const IgnorePointer(
    child: DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.bottomCenter,
          end: Alignment(0, -0.4),
          colors: [Color(0xD9111111), Color(0x00111111)],
        ),
      ),
    ),
  );
}
