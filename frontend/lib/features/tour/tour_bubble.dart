import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';

/// Реплика гида в виде сообщения в чате: аватар «О!», облачко, внизу шаги и кнопки.
/// Сначала «печатает» (три точки), потом показывает текст — читается как живой собеседник, а не справка.
class TourBubble extends StatelessWidget {
  const TourBubble({
    required this.text,
    required this.button,
    required this.onPrimary,
    required this.onSkip,
    super.key,
    this.skip = 'Пропустить',
    this.step,
    this.total,
    this.waiting = false,
  });

  final String text;
  final String button;
  final VoidCallback onPrimary;
  final VoidCallback onSkip;
  final String skip;

  /// Текущий шаг и всего шагов: полоска-индикатор; null — без индикатора (приглашение, прощание).
  final int? step;
  final int? total;

  /// Агент ещё работает: точки и [text] без кнопки «дальше».
  final bool waiting;

  @override
  Widget build(BuildContext context) => Material(type: MaterialType.transparency, child: _chat());

  Widget _chat() => Row(
    crossAxisAlignment: CrossAxisAlignment.end,
    children: [
      const _Avatar(),
      const SizedBox(width: 8),
      Flexible(
        child: DecoratedBox(
          decoration: const BoxDecoration(
            color: Palette.surface,
            borderRadius: BorderRadius.only(
              topLeft: Radius.circular(20),
              topRight: Radius.circular(20),
              bottomRight: Radius.circular(20),
              bottomLeft: Radius.circular(6), // хвостик к аватару, как в мессенджере
            ),
            boxShadow: [BoxShadow(color: Color(0x33000000), blurRadius: 24, offset: Offset(0, 8))],
          ),
          child: Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 12, 10),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Row(
                  children: [
                    Text(
                      'Гид О!дин шаг',
                      style: sans(size: 12, weight: FontWeight.w700, color: Palette.blue),
                    ),
                    const Spacer(),
                    if (step != null && total != null) _Progress(step: step!, total: total!),
                  ],
                ),
                const SizedBox(height: 4),
                _Typed(key: ValueKey(text), text: text, waiting: waiting),
                const SizedBox(height: 10),
                _actions(),
              ],
            ),
          ),
        ),
      ),
    ],
  );

  Widget _actions() => Row(
    children: [
      const Spacer(),
      if (skip.isNotEmpty)
        TextButton(
          onPressed: onSkip,
          style: TextButton.styleFrom(
            foregroundColor: Palette.ink2,
            visualDensity: VisualDensity.compact,
          ),
          child: Text(skip),
        ),
      if (!waiting) ...[
        const SizedBox(width: 4),
        FilledButton(
          onPressed: onPrimary,
          style: FilledButton.styleFrom(visualDensity: VisualDensity.compact),
          child: Text(button),
        ),
      ],
    ],
  );
}

class _Avatar extends StatelessWidget {
  const _Avatar();

  @override
  Widget build(BuildContext context) => Container(
    width: 36,
    height: 36,
    alignment: Alignment.center,
    decoration: const BoxDecoration(
      color: Palette.green,
      shape: BoxShape.circle,
      boxShadow: [BoxShadow(color: Color(0x33000000), blurRadius: 12, offset: Offset(0, 4))],
    ),
    child: Text('О!', style: sans(size: 14, weight: FontWeight.w800)),
  );
}

/// Шаги полоской: текущий — вытянутая пилюля, пройденные — синие точки.
class _Progress extends StatelessWidget {
  const _Progress({required this.step, required this.total});

  final int step;
  final int total;

  @override
  Widget build(BuildContext context) => Semantics(
    label: 'Шаг ${step + 1} из $total',
    excludeSemantics: true,
    child: Row(
      children: [
        for (var i = 0; i < total; i++)
          AnimatedContainer(
            duration: const Duration(milliseconds: 300),
            curve: Curves.easeOutQuart,
            margin: const EdgeInsets.only(left: 4),
            width: i == step ? 18 : 6,
            height: 6,
            decoration: BoxDecoration(
              color: i <= step ? Palette.blue : Palette.line,
              borderRadius: Radii.s,
            ),
          ),
      ],
    ),
  );
}

/// Текст реплики: сначала «печатает», через полсекунды проявляется. Ждём агента — точки остаются.
class _Typed extends StatefulWidget {
  const _Typed({required this.text, required this.waiting, super.key});

  final String text;
  final bool waiting;

  @override
  State<_Typed> createState() => _TypedState();
}

class _TypedState extends State<_Typed> {
  var _shown = false;

  @override
  void initState() {
    super.initState();
    Future<void>.delayed(const Duration(milliseconds: 450), () {
      if (mounted) setState(() => _shown = true);
    });
  }

  @override
  Widget build(BuildContext context) {
    final style = sans(size: 15, height: 1.45, color: widget.waiting ? Palette.ink2 : Palette.ink);
    return AnimatedSize(
      duration: const Duration(milliseconds: 250),
      curve: Curves.easeOutQuart,
      alignment: Alignment.topLeft,
      child: AnimatedSwitcher(
        duration: const Duration(milliseconds: 250),
        child: _shown
            ? Column(
                key: const ValueKey('text'),
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(widget.text, style: style),
                  if (widget.waiting)
                    const Padding(padding: EdgeInsets.only(top: 6), child: _Dots()),
                ],
              )
            : const Padding(
                key: ValueKey('dots'),
                padding: EdgeInsets.symmetric(vertical: 6),
                child: _Dots(),
              ),
      ),
    );
  }
}

/// Три точки «печатает…»: волна прозрачности по кругу.
class _Dots extends StatefulWidget {
  const _Dots();

  @override
  State<_Dots> createState() => _DotsState();
}

class _DotsState extends State<_Dots> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 900))
    ..repeat();

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Semantics(
    label: 'Печатает',
    child: AnimatedBuilder(
      animation: _c,
      builder: (_, _) => Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          for (var i = 0; i < 3; i++)
            Container(
              margin: const EdgeInsets.only(left: 4),
              width: 7,
              height: 7,
              decoration: BoxDecoration(
                color: Palette.ink3.withValues(alpha: .35 + .65 * _wave(i)),
                shape: BoxShape.circle,
              ),
            ),
        ],
      ),
    ),
  );

  double _wave(int i) {
    final t = (_c.value - i / 3) % 1;
    return t < .5 ? t * 2 : (1 - t) * 2;
  }
}
