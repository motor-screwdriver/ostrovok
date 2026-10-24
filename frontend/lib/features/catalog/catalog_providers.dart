import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';

final catalogProvider = FutureProvider<List<FeatureInfo>>((ref) async {
  final r = await ref.watch(apiProvider).getCatalogApi().listFeatures();
  return r.data!.toList();
});

/// Запрос нового признака: createFeature -> request_id, дальше прогресс идёт через featureProgressProvider.
class NewFeatureFlow extends Notifier<AsyncValue<NewFeatureAccepted>?> {
  @override
  AsyncValue<NewFeatureAccepted>? build() => null;

  Future<void> submit(String text) async {
    state = const AsyncLoading();
    try {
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
