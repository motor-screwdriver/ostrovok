import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/app/theme.dart';
import 'package:url_launcher/url_launcher.dart';

/// Шеринг отеля из рилса: ссылкой в Telegram или WhatsApp либо в буфер — ключевое
/// действие ленты. Ведёт на страницу отеля (hash-роут), текст — название отеля.
/// ponytail: без нативного Web Share API и utm-разметки — добавим с продакшн-доменом.
Future<void> shareReel(BuildContext context, Reel reel) async {
  final url = Uri.base.replace(fragment: 'hotel/${reel.hotel.id}').toString();
  final text = '${reel.hotel.name} — подобрал на «О!дин шаг»';
  await showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (sheet) => SafeArea(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          _target(
            sheet,
            context,
            Icons.send_rounded,
            const Color(0xFF229ED9),
            'Telegram',
            () => _open(
              context,
              Uri.parse('https://t.me/share/url?url=${Uri.encodeComponent(url)}&text=${Uri.encodeComponent(text)}'),
            ),
          ),
          _target(
            sheet,
            context,
            Icons.chat_rounded,
            const Color(0xFF25D366),
            'WhatsApp',
            () => _open(context, Uri.parse('https://wa.me/?text=${Uri.encodeComponent('$text $url')}')),
          ),
          _target(sheet, context, Icons.link_rounded, Palette.blue, 'Скопировать ссылку', () async {
            // не ждём буфер: подтверждение показываем сразу, запись идёт сама
            unawaited(Clipboard.setData(ClipboardData(text: url)));
            if (context.mounted) {
              ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Ссылка скопирована')));
            }
          }),
        ],
      ),
    ),
  );
}

Future<void> _open(BuildContext context, Uri uri) async {
  final ok = await launchUrl(uri, mode: LaunchMode.externalApplication);
  if (!ok && context.mounted) {
    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Не удалось открыть мессенджер')));
  }
}

Widget _target(
  BuildContext sheet,
  BuildContext context,
  IconData icon,
  Color color,
  String title,
  Future<void> Function() run,
) => ListTile(
  leading: Icon(icon, color: color),
  title: Text(title),
  onTap: () {
    Navigator.pop(sheet);
    unawaited(run());
  },
);
