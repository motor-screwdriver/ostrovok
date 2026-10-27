import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/features/search/search_providers.dart';

/// Коды признаков последней выдачи для этого отеля (совпадения карточки), через запятую.
/// Выдачу только читаем: если её нет (открыли отель по ссылке), кодов нет — бэкенд берёт все пожелания про фасад.
final searchCodesProvider = Provider.family<String, String>((ref, hotelId) {
  if (!ref.exists(searchProvider)) return '';
  final results = ref.watch(searchProvider).asData?.value?.results;
  final hit = results?.where((r) => r.hotel.id == hotelId).firstOrNull;
  if (hit == null) return '';
  return {for (final m in hit.matches) m.featureCode}.join(',');
});

typedef RoomRequestKey = ({String hotelId, String codes});

final roomRequestProvider = FutureProvider.autoDispose.family<RoomRequest, RoomRequestKey>((
  ref,
  key,
) async {
  final r = await ref
      .watch(apiProvider)
      .getHotelsApi()
      .getRoomRequest(hotelId: key.hotelId, codes: key.codes.isEmpty ? null : key.codes);
  return r.data!;
});
