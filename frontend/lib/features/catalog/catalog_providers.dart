import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';
import 'package:odin_app/api/serializers.dart';

final catalogProvider = FutureProvider<List<FeatureInfo>>((ref) async {
  final r = await ref.watch(apiProvider).getCatalogApi().listFeatures();
  return r.data!.toList();
});

/// Запрос нового признака: createFeature -> request_id, дальше прогресс идёт через featureProgressProvider.
class NewFeatureFlow extends Notifier<AsyncValue<NewFeatureAccepted>?> {
  @override
  AsyncValue<NewFeatureAccepted>? build() => null;

  Future<void> submit(String text, {List<String>? hotelIds}) async {
    state = const AsyncLoading();
    try {
      if (hotelIds != null) {
        final reply = await ref
            .read(dioProvider)
            .post<Object>(
              '/api/v1/catalog/features',
              data: {'text': text, 'hotel_ids': hotelIds.take(5).toList()},
            );
        state = AsyncData(
          odinSerializers.deserializeWith(NewFeatureAccepted.serializer, reply.data)!,
        );
        ref.invalidate(catalogProvider);
        return;
      }
      final r = await ref
          .read(apiProvider)
          .getCatalogApi()
          .createFeature(newFeatureRequest: NewFeatureRequest((b) => b.text = text));
      state = AsyncData(r.data!);
      ref.invalidate(catalogProvider);
    } on Object catch (e, st) {
      state = AsyncError(e, st);
    }
  }
}

final NotifierProvider<NewFeatureFlow, AsyncValue<NewFeatureAccepted>?> newFeatureFlowProvider =
    NotifierProvider<NewFeatureFlow, AsyncValue<NewFeatureAccepted>?>(NewFeatureFlow.new);

/// Для кого показывать прогресс: id из адреса или только что созданный запрос.
String? activeRequestId(String? fromUrl, AsyncValue<NewFeatureAccepted>? flow) {
  final accepted = flow?.asData?.value;
  return accepted != null && !accepted.reused ? accepted.requestId : fromUrl;
}
