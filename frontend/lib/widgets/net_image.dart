import 'dart:async';

import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_cache_manager/flutter_cache_manager.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/config.dart';

/// Ссылки на фото для показа: Commons режет превью стандартными шагами (…330/500/960/1280 px), бэкенд отдаёт
/// 330 px через наш кэш. Крупный показ — [px], при ошибке (оригинал уже уже [px]) — 330 px, затем оригинал.
List<String> photoUrls(Media? m, {int px = 330}) {
  final thumb = m?.thumbUrl;
  return [
    if (thumb != null && px != 330 && thumb.contains('/330px-'))
      thumb.replaceFirst('/330px-', '/${px}px-'),
    ?thumb,
    if (m != null && m.url.isNotEmpty) m.url,
  ];
}

/// Дисковый кэш фото; null — DefaultCacheManager. Тесты подменяют на кэш в памяти (нет path_provider/sqflite).
@visibleForTesting
BaseCacheManager? imageCacheManager;

/// Сетевая картинка: путь шлюза → абсолютный URL, дисковый кэш на Android/iOS (кэш браузера в web),
/// декодирование под размер на экране (а не в полном разрешении), запасные адреса по очереди, затем [fallback].
class NetImage extends StatelessWidget {
  const NetImage(
    this.urls, {
    required this.fallback,
    super.key,
    this.width,
    this.height,
    this.fit = BoxFit.cover,
    this.semanticLabel,
    this.errorFallback,
  });

  final List<String> urls;
  final Widget fallback;
  final double? width;
  final double? height;
  final BoxFit fit;
  final String? semanticLabel;
  final Widget? errorFallback;

  @override
  Widget build(BuildContext context) {
    if (urls.isEmpty) return errorFallback ?? fallback;
    final dpr = MediaQuery.devicePixelRatioOf(context);
    return LayoutBuilder(
      builder: (context, box) {
        final w = width ?? box.maxWidth;
        final image = CachedNetworkImage(
          imageUrl: gatewayUrl(urls.first, pageOrigin: kIsWeb ? Uri.base : null),
          cacheManager: imageCacheManager,
          width: width,
          height: height,
          fit: fit,
          memCacheWidth: w.isFinite ? (w * dpr).round() : null,
          fadeInDuration: const Duration(milliseconds: 150),
          placeholder: (_, _) => fallback,
          errorWidget: (_, _, _) => NetImage(
            urls.sublist(1),
            fallback: fallback,
            width: width,
            height: height,
            fit: fit,
            semanticLabel: semanticLabel,
            errorFallback: errorFallback,
          ),
        );
        return semanticLabel == null
            ? image
            : Semantics(label: semanticLabel, image: true, child: image);
      },
    );
  }
}

/// Прогрев: фото следующих карточек/рилсов скачиваются и декодируются заранее (под ту же ширину [width],
/// что и у [NetImage], — тот же ключ кэша), к показу они уже готовы.
void precachePhotos(BuildContext context, Iterable<String> urls, {required double width}) {
  final px = (width * MediaQuery.devicePixelRatioOf(context)).round();
  for (final u in urls) {
    final provider = CachedNetworkImageProvider(
      gatewayUrl(u, pageOrigin: kIsWeb ? Uri.base : null),
      cacheManager: imageCacheManager,
    );
    unawaited(
      precacheImage(ResizeImage.resizeIfNeeded(px, null, provider), context, onError: (_, _) {}),
    );
  }
}
