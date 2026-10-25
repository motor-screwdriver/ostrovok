import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/serializers.dart';
import 'package:odin_app/core/details.dart';

const researchLabels = {
  'confirmed': 'Проверено',
  'hotelier_attested': 'Подтверждено отельером',
  'no_data': 'Нет данных',
  'queued': 'Ожидает проверки',
  'running': 'Проверяем источники',
  'unconfirmed': 'Не удалось подтвердить',
  'awaiting_hotelier': 'Уточняем у отеля',
  'stale': 'Требуется повторная проверка',
  'conflict': 'Есть противоречие',
  'unavailable': 'Источник временно недоступен',
};

bool searchActive(SearchResponse response) =>
    [...response.results, ...?response.needsVerification].any(
      (r) => r.matches.any(
        (m) =>
            plain(m.details)['research_active'] == true ||
            plain(m.details)['research_status'] == 'awaiting_hotelier',
      ),
    ) ||
    response.pendingFeatures.any(
      (p) =>
          p.status == PendingFeatureStatusEnum.creating ||
          p.status == PendingFeatureStatusEnum.computing,
    );

/// Refresh uses the saved parse; it neither creates collection jobs nor calls an LLM.
Future<SearchResponse> refreshSearch(Dio dio, String id) async {
  final reply = await dio.get<Object>('/api/v1/search/$id');
  final parsed = odinSerializers.deserializeWith(SearchResponse.serializer, reply.data)!;
  return parsed;
}

/// At most five minutes; disposal cancels the timer before another HTTP request.
Stream<SearchResponse> followSearch(
  Ref ref,
  Dio dio,
  SearchResponse initial,
  Duration interval,
) async* {
  var current = initial;
  var disposed = false;
  Timer? timer;
  Completer<void>? pause;
  ref.onDispose(() {
    disposed = true;
    timer?.cancel();
    if (pause != null && !pause.isCompleted) pause.complete();
  });
  yield current;
  for (var i = 0; i < 60 && searchActive(current) && !disposed; i++) {
    pause = Completer<void>();
    timer = Timer(interval, () => pause!.complete());
    await pause.future;
    if (disposed) return;
    try {
      current = await refreshSearch(dio, current.queryId);
    } on Object {
      return; // Keep the last truthful results; explicit refresh remains available.
    }
    if (!disposed) yield current;
  }
}
