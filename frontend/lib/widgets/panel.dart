import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Белая поверхность на сером фоне страницы: без рамки и тени, радиус 12.
/// Внутри — только разделители и плоские строки, не вложенные карточки.
class Panel extends StatelessWidget {
  const Panel({required this.child, super.key, this.title, this.icon, this.trailing, this.padding});

  final String? title;
  final IconData? icon;
  final Widget? trailing;
  final Widget child;
  final EdgeInsetsGeometry? padding;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: const BoxDecoration(
        color: Palette.surface,
        borderRadius: Radii.m,
        boxShadow: softShadow,
      ),
      child: Padding(
        padding: padding ?? const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (title != null) ...[
              Row(
                children: [
                  if (icon != null) ...[
                    Icon(icon, size: 22, color: Palette.blue),
                    const SizedBox(width: 8),
                  ],
                  Expanded(
                    child: Semantics(
                      header: true,
                      child: Text(title!, style: Theme.of(context).textTheme.titleMedium),
                    ),
                  ),
                  ?trailing,
                ],
              ),
              const SizedBox(height: 12),
            ],
            child,
          ],
        ),
      ),
    );
  }
}

/// Мягкий блок-подложка (доказательство, разбор ответа): тонированный фон, без полос и рамок.
class AccentBox extends StatelessWidget {
  const AccentBox({
    required this.child,
    super.key,
    this.color = Palette.page,
    this.padding = const EdgeInsets.all(12),
  });

  final Widget child;
  final Color color;
  final EdgeInsetsGeometry padding;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: BoxDecoration(color: color, borderRadius: Radii.s),
    child: Padding(padding: padding, child: child),
  );
}
