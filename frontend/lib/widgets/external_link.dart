import 'package:flutter/material.dart';
import 'package:odin_app/app/theme.dart';
import 'package:url_launcher/url_launcher.dart';

/// Ссылка на внешний источник (открывается в новой вкладке/браузере).
class ExternalLink extends StatelessWidget {
  const ExternalLink({required this.url, required this.label, super.key});

  final String url;
  final String label;

  @override
  Widget build(BuildContext context) {
    final uri = Uri.tryParse(url);
    return Semantics(
      link: true,
      label: '$label: $url',
      excludeSemantics: true,
      child: InkWell(
        onTap: uri == null ? null : () => launchUrl(uri, mode: LaunchMode.externalApplication),
        borderRadius: radius,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 44),
          child: Align(
            alignment: Alignment.centerLeft,
            widthFactor: 1,
            child: Text(
              label,
              style: sans(
                size: 13,
                weight: FontWeight.w500,
                color: Palette.blue,
              ).copyWith(decoration: TextDecoration.underline),
            ),
          ),
        ),
      ),
    );
  }
}
