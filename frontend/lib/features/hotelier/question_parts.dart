import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Мелкие части карточки вопроса: значок признака, реплика отельера, «разбираем ответ».
class QuestionBadge extends StatelessWidget {
  const QuestionBadge({required this.icon, required this.done, super.key});

  final IconData icon;
  final bool done;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(
      color: done ? Palette.greenTint : Palette.blueTint,
      shape: BoxShape.circle,
    ),
    child: SizedBox.square(
      dimension: 36,
      child: Icon(icon, size: 20, color: done ? Palette.greenInk : Palette.blue),
    ),
  );
}

class AnswerBubble extends StatelessWidget {
  const AnswerBubble({required this.text, super.key});

  final String text;

  @override
  Widget build(BuildContext context) => ConstrainedBox(
    constraints: const BoxConstraints(maxWidth: 520),
    child: DecoratedBox(
      decoration: const BoxDecoration(color: Palette.blueTint, borderRadius: Radii.m),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        child: Text(text, style: sans()),
      ),
    ),
  );
}

class ParsingNote extends StatelessWidget {
  const ParsingNote({super.key});

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    label: 'Разбираем ответ',
    child: SizedBox(
      width: 200,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const ClipRRect(borderRadius: Radii.s, child: LinearProgressIndicator(minHeight: 4)),
          const SizedBox(height: 6),
          Text('Разбираем ответ', style: Theme.of(context).textTheme.bodySmall),
        ],
      ),
    ),
  );
}
