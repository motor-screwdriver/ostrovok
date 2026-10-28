import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/core/format.dart';
import 'package:odin_app/features/tour/tour_target.dart';
import 'package:odin_app/widgets/hotel_photo.dart';

/// Шапка кабинета: чей это кабинет (фото, название, район) и ссылка «как вас видят гости».
class CabinetHeader extends StatelessWidget {
  const CabinetHeader({required this.hotelId, required this.hotel, super.key});

  final String hotelId;
  final HotelSummary? hotel;

  @override
  Widget build(BuildContext context) {
    final narrow = MediaQuery.widthOf(context) < 600;
    final h = hotel;
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 12, 16, 12),
      child: Row(
        children: [
          IconButton(
            tooltip: 'Другой отель',
            icon: const Icon(Icons.arrow_back_rounded),
            onPressed: () => context.go('/hotelier'),
          ),
          const SizedBox(width: 4),
          HotelPhoto(url: h?.photoUrl, width: narrow ? 44 : 56, height: narrow ? 44 : 56),
          const SizedBox(width: 14),
          Expanded(child: _name(h, narrow: narrow)),
          TourTarget(
            id: 'cabinet_preview',
            child: narrow
                ? IconButton(
                    tooltip: 'Как вас видят гости',
                    icon: const Icon(Icons.visibility_outlined),
                    onPressed: () => context.go('/hotel/$hotelId'),
                  )
                : OutlinedButton.icon(
                    onPressed: () => context.go('/hotel/$hotelId'),
                    icon: const Icon(Icons.visibility_outlined, size: 18),
                    label: const Text('Как вас видят гости'),
                  ),
          ),
        ],
      ),
    );
  }

  Widget _name(HotelSummary? h, {required bool narrow}) {
    final stars = h?.stars?.round() ?? 0;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          h?.name ?? 'Кабинет отельера',
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
          style: sans(size: narrow ? 19 : 24, weight: FontWeight.w700, height: 1.2),
        ),
        if (h != null)
          Text.rich(
            TextSpan(
              children: [
                if (stars > 0)
                  TextSpan(
                    text: '${'★' * stars}  ',
                    style: sans(size: 13, color: Palette.sunset),
                  ),
                TextSpan(text: h.district ?? 'Барселона'),
              ],
            ),
            style: sans(size: 13, color: Palette.ink2),
          ),
      ],
    );
  }
}

/// Зачем отвечать: сколько вопросов осталось, сколько раз гости это искали, и полоска прогресса.
class CabinetImpact extends StatelessWidget {
  const CabinetImpact({required this.questions, super.key});

  final List<HotelierQuestion> questions;

  @override
  Widget build(BuildContext context) {
    final open = questions.where((q) => q.status == HotelierQuestionStatusEnum.open).toList();
    final demand = open.fold<int>(0, (s, q) => s + (q.demand ?? 0));
    final done = questions.length - open.length;
    final finished = open.isEmpty;
    return DecoratedBox(
      decoration: BoxDecoration(
        color: finished ? Palette.greenTint : Palette.surface,
        borderRadius: Radii.m,
        border: Border.all(color: finished ? Palette.greenTint : Palette.line),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              finished
                  ? 'Все вопросы отвечены'
                  : 'Осталось ответить: ${plural(open.length, ('вопрос', 'вопроса', 'вопросов'))}',
              style: sans(size: 16, weight: FontWeight.w700),
            ),
            const SizedBox(height: 4),
            Text(
              finished
                  ? 'Гости находят отель по всему, что вы подтвердили.'
                  : demand > 0
                  ? 'Гости искали это ${plural(demand, ('раз', 'раза', 'раз'))} за 30 дней. '
                        'Каждый ответ добавляет запросы, по которым вас найдут.'
                  : 'Каждый ответ добавляет запросы, по которым вас найдут.',
              style: sans(size: 14, color: Palette.ink2, height: 1.4),
            ),
            if (questions.isNotEmpty) ...[const SizedBox(height: 12), _progress(done)],
          ],
        ),
      ),
    );
  }

  Widget _progress(int done) => Row(
    children: [
      Expanded(
        child: ClipRRect(
          borderRadius: Radii.s,
          child: LinearProgressIndicator(
            value: done / questions.length,
            minHeight: 6,
            backgroundColor: Palette.page,
            color: Palette.greenInk,
          ),
        ),
      ),
      const SizedBox(width: 12),
      Text(
        'отвечено $done из ${questions.length}',
        style: numeric(size: 13, weight: FontWeight.w600),
      ),
    ],
  );
}
