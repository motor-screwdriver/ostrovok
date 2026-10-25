import 'dart:async';

import 'package:built_collection/built_collection.dart';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/hotel/hotel_providers.dart';
import 'package:odin_app/features/hotel/summary_strip.dart';
import 'package:odin_app/features/search/card_pills.dart';
import 'package:odin_app/widgets/states.dart';
import 'package:odin_app/widgets/status_mark.dart';

/// Выпадающая справка по отелю из рилса: что нашлось по запросу (статусы и значения),
/// «Главное» об отеле из его карточки, фото и полное объяснение; внизу — переход к отелю.
/// На вебе живёт в панели справа от ленты, на мобилке — в шторке снизу.
class ReelDetails extends ConsumerWidget {
  const ReelDetails({required this.reel, this.onClose, super.key});

  final Reel reel;

  /// Крестик: есть только у боковой панели, у шторки есть ручка.
  final VoidCallback? onClose;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final detail = ref.watch(hotelProvider(reel.hotel.id));
    return Material(
      color: Palette.page,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _header(context),
          Expanded(
            child: ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
              children: [
                _photos(),
                _section(context, 'По вашему запросу', Icons.manage_search_rounded),
                for (final m in pillMatches(reel.matches)) ...[_MatchRow(m), const SizedBox(height: 12)],
                detail.maybeWhen(
                  data: (d) => Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: SummaryStrip(features: d.features.toList()),
                  ),
                  orElse: () => const Skeleton(lines: 2),
                ),
                _section(context, 'Почему этот отель', Icons.auto_awesome_rounded),
                Text(reel.explanation.text, style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
          ),
          _footer(context),
        ],
      ),
    );
  }

  /// Шапка: название крупно, адрес, звёзды; крестик закрывает панель.
  Widget _header(BuildContext context) {
    final hotel = reel.hotel;
    final stars = hotel.stars?.round() ?? 0;
    return Material(
      color: Palette.surface,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(20, 16, 8, 16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    hotel.name,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 6),
                  Wrap(
                    crossAxisAlignment: WrapCrossAlignment.center,
                    spacing: 10,
                    children: [
                      for (var i = 0; i < stars; i++)
                        const Icon(Icons.star_rounded, size: 18, color: Palette.amber),
                      if (hotel.address != null)
                        Text(hotel.address!, style: Theme.of(context).textTheme.bodySmall),
                    ],
                  ),
                ],
              ),
            ),
            if (onClose != null)
              IconButton(
                tooltip: 'Закрыть',
                onPressed: onClose,
                icon: const Icon(Icons.close_rounded, size: 22, color: Palette.ink2),
              ),
          ],
        ),
      ),
    );
  }

  /// Фото отеля каруселью: свайп по горизонтали, счётчик снизу; пусто — не показываем.
  Widget _photos() {
    if (reel.photos.isEmpty) return const SizedBox.shrink();
    return Padding(padding: const EdgeInsets.only(bottom: 16), child: _PhotoCarousel(photos: reel.photos));
  }

  Widget _section(BuildContext context, String title, IconData icon) => Padding(
    padding: const EdgeInsets.only(top: 8, bottom: 12),
    child: Row(
      children: [
        Icon(icon, size: 20, color: Palette.blue),
        const SizedBox(width: 8),
        Text(title, style: Theme.of(context).textTheme.titleSmall),
      ],
    ),
  );

  Widget _footer(BuildContext context) => Padding(
    padding: const EdgeInsets.all(16),
    child: SizedBox(
      width: double.infinity,
      child: FilledButton.tonalIcon(
        onPressed: () => context.go('/hotel/${reel.hotel.id}'),
        icon: const Icon(Icons.hotel_rounded),
        label: const Text('Всё об отеле'),
      ),
    ),
  );
}

/// Карусель фото: крупный кадр на всю ширину панели, свайп по горизонтали.
class _PhotoCarousel extends StatefulWidget {
  const _PhotoCarousel({required this.photos});

  final BuiltList<Media> photos;

  @override
  State<_PhotoCarousel> createState() => _PhotoCarouselState();
}

class _PhotoCarouselState extends State<_PhotoCarousel> {
  static const _slideDuration = Duration(seconds: 4);

  final _controller = PageController();
  var _index = 0;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _arm();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller.dispose();
    super.dispose();
  }

  /// Слайд листается сам каждые 4 с; ручной свайп перезапускает отсчёт.
  void _arm() {
    _timer?.cancel();
    _timer = Timer.periodic(_slideDuration, (_) => _next());
  }

  void _next() {
    if (!mounted || widget.photos.length < 2) return;
    _controller.animateToPage(
      (_index + 1) % widget.photos.length,
      duration: const Duration(milliseconds: 350),
      curve: Curves.easeOut,
    );
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 220,
      child: ScrollConfiguration(
        // свайп мышью на ПК, не только пальцем
        behavior: ScrollConfiguration.of(context).copyWith(dragDevices: _dragDevices),
        child: Stack(
          children: [
            PageView.builder(
            controller: _controller,
            itemCount: widget.photos.length,
            onPageChanged: (i) {
              setState(() => _index = i);
              _arm();
            },
            itemBuilder: (context, i) => Padding(
              padding: const EdgeInsets.symmetric(horizontal: 2),
              child: ClipRRect(
                borderRadius: Radii.m,
                child: Image.network(
                  widget.photos[i].url,
                  fit: BoxFit.cover,
                  cacheWidth: 880, // панель 400px @2x: декод без лага, качество на глаз то же
                  errorBuilder: (_, _, _) => const ColoredBox(color: Palette.page),
                ),
              ),
            ),
          ),
            Positioned(
              right: 12,
              bottom: 12,
              child: Semantics(
                label: 'Фото ${_index + 1} из ${widget.photos.length}',
                excludeSemantics: true,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: const BoxDecoration(color: Colors.white, borderRadius: Radii.s),
                  child: Text(
                    '${_index + 1}/${widget.photos.length}',
                    style: numeric(size: 12, weight: FontWeight.w700),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Устройства, которыми можно таскать карусель: палец, мышь, стилус, тачпад.
const _dragDevices = {PointerDeviceKind.touch, PointerDeviceKind.mouse, PointerDeviceKind.stylus, PointerDeviceKind.trackpad};

/// Признак из запроса: статус, значение крупно и где оно измерено («западный фасад, с 5-го этажа»).
class _MatchRow extends StatelessWidget {
  const _MatchRow(this.m);
  final FeatureMatch m;

  @override
  Widget build(BuildContext context) {
    final value = formatValue(m.value, unit: m.unit, code: m.featureCode);
    final where = m.unitLabel;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        StatusMark(MatchStatus.parse(m.status.name), size: 26),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(m.title, style: Theme.of(context).textTheme.titleMedium),
              if (value.isNotEmpty)
                Text(value, style: Theme.of(context).textTheme.bodyLarge?.copyWith(fontWeight: FontWeight.w600)),
              if (where != null) Text(where, style: Theme.of(context).textTheme.bodySmall),
            ],
          ),
        ),
      ],
    );
  }
}
