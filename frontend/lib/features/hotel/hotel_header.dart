import 'dart:async';

import 'package:flutter/material.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:odin_app/widgets/panel.dart';
import 'package:odin_app/widgets/status_mark.dart';
import 'package:url_launcher/url_launcher.dart';

String? _credit(Media? m) => m == null
    ? null
    : [
        m.title,
        m.author,
        m.license,
        m.source_,
      ].whereType<String>().where((s) => s.isNotEmpty).join(' · ');

/// Шапка: фото с «©» в углу, название (на широком), звёзды, адрес, сайт.
class HotelHeader extends StatelessWidget {
  const HotelHeader({required this.detail, required this.wide, super.key});

  final HotelDetail detail;
  final bool wide;

  @override
  Widget build(BuildContext context) {
    final h = detail.hotel;
    final media = detail.media.isEmpty ? null : detail.media.first;
    final place = [?h.district, ?h.address].join(' · ');
    final site = detail.website;
    return Panel(
      padding: const EdgeInsets.all(12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _Photo(
            url: heroUrl(media) ?? h.photoUrl,
            credit: _credit(media),
            height: wide ? 320 : 220,
          ),
          const SizedBox(height: 12),
          if (wide) ...[
            Semantics(
              header: true,
              child: Text(h.name, style: Theme.of(context).textTheme.headlineSmall),
            ),
            const SizedBox(height: 4),
          ],
          if (h.stars != null && h.stars! > 0) _Stars(h.stars!.round()),
          if (place.isNotEmpty) _Place(place),
          if (site != null && site.isNotEmpty) _Site(site),
        ],
      ),
    );
  }
}

class _Place extends StatelessWidget {
  const _Place(this.text);

  final String text;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 4),
    child: Row(
      children: [
        const Icon(Icons.location_on_rounded, size: 18, color: Palette.ink3),
        const SizedBox(width: 4),
        Expanded(child: Text(text, style: Theme.of(context).textTheme.bodySmall)),
      ],
    ),
  );
}

class _Site extends StatelessWidget {
  const _Site(this.url);

  final String url;

  @override
  Widget build(BuildContext context) => TextButton.icon(
    onPressed: () {
      final uri = Uri.tryParse(url);
      if (uri != null) unawaited(launchUrl(uri, mode: LaunchMode.externalApplication));
    },
    icon: const Icon(Icons.open_in_new_rounded, size: 18),
    label: const Text('Сайт отеля'),
  );
}

class _Stars extends StatelessWidget {
  const _Stars(this.count);

  final int count;

  @override
  Widget build(BuildContext context) => Semantics(
    label: '$count звёзд',
    child: ExcludeSemantics(
      child: Row(
        children: [
          for (var i = 0; i < count; i++)
            const Icon(Icons.star_rounded, size: 20, color: Palette.sunset),
        ],
      ),
    ),
  );
}

class _Photo extends StatelessWidget {
  const _Photo({required this.url, required this.credit, required this.height});

  final String? url;
  final String? credit;
  final double height;

  @override
  Widget build(BuildContext context) {
    final u = url;
    const placeholder = CustomPaint(painter: _HatchPainter());
    return ClipRRect(
      borderRadius: Radii.l,
      child: SizedBox(
        height: height,
        width: double.infinity,
        child: Stack(
          fit: StackFit.expand,
          children: [
            if (u == null || u.isEmpty)
              placeholder
            else
              Image.network(
                u,
                fit: BoxFit.cover,
                semanticLabel: 'Фото отеля',
                errorBuilder: (_, _, _) => placeholder,
                loadingBuilder: (_, child, p) => p == null ? child : placeholder,
              ),
            if (credit != null && credit!.isNotEmpty) _Credit(credit!),
          ],
        ),
      ),
    );
  }
}

class _Credit extends StatelessWidget {
  const _Credit(this.text);

  final String text;

  @override
  Widget build(BuildContext context) => Positioned(
    right: 0,
    bottom: 0,
    child: Tooltip(
      message: 'Фото: $text',
      triggerMode: TooltipTriggerMode.tap,
      child: const SizedBox(
        width: 44,
        height: 44,
        child: Center(
          child: DecoratedBox(
            decoration: BoxDecoration(color: Color(0x99000000), shape: BoxShape.circle),
            child: Padding(
              padding: EdgeInsets.all(4),
              child: Icon(Icons.copyright_rounded, size: 16, color: Colors.white),
            ),
          ),
        ),
      ),
    ),
  );
}

class _HatchPainter extends CustomPainter {
  const _HatchPainter();

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = Palette.page);
    paintHatch(canvas, Offset.zero & size, Palette.line, step: 6);
  }

  @override
  bool shouldRepaint(_HatchPainter old) => false;
}

/// Оригинал с Commons бывает в десятки мегабайт: берём стандартное превью 960 px.
String? heroUrl(Media? m) {
  final thumb = m?.thumbUrl;
  if (thumb != null && thumb.contains('/330px-')) return thumb.replaceFirst('/330px-', '/960px-');
  return thumb ?? m?.url;
}
