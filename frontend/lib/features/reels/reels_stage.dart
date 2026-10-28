import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/features/reels/reel_controls.dart';

/// На компьютере — портретный кадр Shorts и отдельные кнопки перелистывания.
/// На телефоне кадр занимает весь экран; справка открывается шторкой.
class ReelsStage extends StatelessWidget {
  const ReelsStage({
    required this.child,
    required this.toolbar,
    required this.onPrevious,
    required this.onNext,
    this.details,
    super.key,
  });

  final Widget child;
  final Widget toolbar;
  final Widget? details;
  final VoidCallback onPrevious;
  final VoidCallback onNext;

  @override
  Widget build(BuildContext context) => ColoredBox(
    color: Palette.ink,
    child: Column(
      children: [
        SizedBox(height: 64, child: toolbar),
        Expanded(
          child: Row(
            children: [
              Expanded(child: _frame(context)),
              if (details != null) SizedBox(width: 360, child: details),
            ],
          ),
        ),
      ],
    ),
  );

  Widget _frame(BuildContext context) {
    if (MediaQuery.sizeOf(context).width < 720) return child;
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Flexible(
            child: AspectRatio(
              aspectRatio: 9 / 16,
              child: ClipRRect(borderRadius: Radii.l, child: child),
            ),
          ),
          const SizedBox(width: 24),
          Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              CircleButton(
                icon: Icons.arrow_upward_rounded,
                tooltip: 'Предыдущий отель',
                onTap: onPrevious,
              ),
              const SizedBox(height: 16),
              CircleButton(
                icon: Icons.arrow_downward_rounded,
                tooltip: 'Следующий отель',
                onTap: onNext,
              ),
            ],
          ),
        ],
      ),
    );
  }
}
