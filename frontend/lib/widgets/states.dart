import 'package:flutter/material.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/app/theme.dart';

/// Скелетон: серые блоки в форме будущего контента (без мерцания).
class Skeleton extends StatelessWidget {
  const Skeleton({super.key, this.lines = 3, this.label = 'Загрузка'});

  final int lines;
  final String label;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: label,
      liveRegion: true,
      child: ExcludeSemantics(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              for (var i = 0; i < lines; i++) ...[
                Row(
                  children: [
                    _block(width: 72, height: 56),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          FractionallySizedBox(
                            widthFactor: i.isEven ? 0.7 : 0.5,
                            child: _block(height: 14),
                          ),
                          const SizedBox(height: 8),
                          FractionallySizedBox(widthFactor: 0.9, child: _block(height: 10)),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 20),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _block({required double height, double? width}) => Container(
    key: const ValueKey('skeleton-block'),
    width: width,
    height: height,
    decoration: const BoxDecoration(color: Palette.line, borderRadius: Radii.s),
  );
}

/// Ошибка понятным языком + «Повторить».
class ErrorView extends StatelessWidget {
  const ErrorView({required this.error, required this.onRetry, super.key});

  final Object error;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => _Message(
    icon: Icons.cloud_off_rounded,
    title: 'Не получилось загрузить',
    text: userMessage(error),
    action: FilledButton.icon(
      onPressed: onRetry,
      icon: const Icon(Icons.refresh_rounded),
      label: const Text('Повторить'),
    ),
  );
}

class EmptyView extends StatelessWidget {
  const EmptyView({
    required this.title,
    required this.text,
    super.key,
    this.action,
    this.icon = Icons.search_off_rounded,
  });

  final String title;
  final String text;
  final Widget? action;
  final IconData icon;

  @override
  Widget build(BuildContext context) =>
      _Message(icon: icon, title: title, text: text, action: action);
}

class _Message extends StatelessWidget {
  const _Message({required this.icon, required this.title, required this.text, this.action});

  final IconData icon;
  final String title;
  final String text;
  final Widget? action;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      liveRegion: true,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 40, color: Palette.ink3),
            const SizedBox(height: 12),
            Text(
              title,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 4),
            Text(text, textAlign: TextAlign.center, style: Theme.of(context).textTheme.bodySmall),
            if (action != null) ...[const SizedBox(height: 16), action!],
          ],
        ),
      ),
    );
  }
}
