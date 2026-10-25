import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Выдача для ленты (рилсов) по отправленному запросу; null — поиск ещё не запускали.
final reelsProvider = FutureProvider<ReelsResponse?>((ref) async {
  final query = ref.watch(queryProvider);
  if (query == null) return null;
  final r = await ref
      .watch(apiProvider)
      .getSearchApi()
      .searchReels(
        searchRequest: SearchRequest(
          (b) => b
            ..query = query
            ..limit = 15,
        ),
      );
  return r.data;
});
