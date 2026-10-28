import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/catalog/scenarios.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Три шага: что делать и что получишь. Иконка + глагол + одна строка, без карточек.
const _steps = [
  (Icons.edit_note_rounded, 'Опишите', 'как другу: «тихо, вид на закат, до моря пешком»'),
  (
    Icons.fact_check_rounded,
    'Проверьте',
    'у каждого совпадения есть источник: карта шума, расчёт солнца, ответ отеля',
  ),
  (Icons.compare_arrows_rounded, 'Сравните', 'отметьте 2–3 отеля и откройте их рядом'),
];

/// Первый экран до поиска: зачем сервис, как им пользоваться, пример в одно нажатие.
/// Цель — первый результат за один клик, а не обучение (онбординг «показать, а не рассказать»).
class Welcome extends ConsumerWidget {
  const Welcome({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final phone = MediaQuery.sizeOf(context).width < 600; // в шторке над картой место дорого
    return Semantics(
      liveRegion: true,
      child: Padding(
        padding: phone
            ? const EdgeInsets.fromLTRB(20, 8, 20, 24)
            : const EdgeInsets.fromLTRB(24, 24, 24, 32),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _headline(text, size: phone ? 24 : 30),
            const SizedBox(height: 8),
            Text(
              'Не фильтры, а ваши слова. Каждое условие проверяем по открытым данным и показываем, откуда знаем.',
              style: text.bodyMedium?.copyWith(color: Palette.ink2),
            ),
            const SizedBox(height: 16),
            _exampleButton(ref),
            const SizedBox(height: 6),
            Text('«${exampleQueries.first}»', style: text.bodySmall),
            const SizedBox(height: 24),
            Text('Готовые сценарии', style: text.bodySmall?.copyWith(fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            ScenarioChips(onPick: ref.read(queryProvider.notifier).submit),
            const SizedBox(height: 24),
            for (final (i, s) in _steps.indexed)
              _Step(n: i + 1, icon: s.$1, title: s.$2, text: s.$3),
            const SizedBox(height: 12),
            const _ForHotels(),
          ],
        ),
      ),
    );
  }

  /// Заголовок с синим акцентом на ключевых словах.
  Widget _headline(TextTheme text, {required double size}) => Text.rich(
    TextSpan(
      style: text.titleLarge?.copyWith(
        fontSize: size,
        height: 1.2,
        fontWeight: FontWeight.w700,
        letterSpacing: -0.5,
      ),
      children: const [
        TextSpan(text: 'Отели Барселоны по тому, что '),
        TextSpan(
          text: 'важно вам',
          style: TextStyle(color: Palette.blue),
        ),
      ],
    ),
  );

  Widget _exampleButton(WidgetRef ref) => FilledButton.icon(
    onPressed: () => ref.read(queryProvider.notifier).submit(exampleQueries.first),
    style: FilledButton.styleFrom(
      minimumSize: const Size(0, 52),
      textStyle: sans(size: 16, weight: FontWeight.w500),
    ),
    icon: const Icon(Icons.play_arrow_rounded),
    label: const Text('Показать на примере'),
  );
}

class _Step extends StatelessWidget {
  const _Step({required this.n, required this.icon, required this.title, required this.text});

  final int n;
  final IconData icon;
  final String title;
  final String text;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: Semantics(
      label: 'Шаг $n. $title: $text',
      excludeSemantics: true,
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: const BoxDecoration(color: Palette.greenTint, shape: BoxShape.circle),
            child: Icon(icon, size: 22, color: Palette.greenInk),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Text.rich(
              TextSpan(
                children: [
                  TextSpan(
                    text: '$title  ',
                    style: sans(size: 15, weight: FontWeight.w700),
                  ),
                  TextSpan(
                    text: text,
                    style: sans(size: 14, color: Palette.ink2),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    ),
  );
}

/// Вход для второй аудитории: отельеру объясняет, зачем ему вкладка «Отельеру».
class _ForHotels extends StatelessWidget {
  const _ForHotels();

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      const Divider(height: 1, color: Palette.line),
      const SizedBox(height: 12),
      TextButton.icon(
        onPressed: () => context.go('/hotelier'),
        icon: const Icon(Icons.storefront_rounded),
        label: const Text('Вы отельер? Посмотрите, что о вас знают'),
      ),
    ],
  );
}
