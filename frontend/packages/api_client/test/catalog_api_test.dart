import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for CatalogApi
void main() {
  final instance = OdinApi().getCatalogApi();

  group(CatalogApi, () {
    // Новый признак из текстового описания (агент нового признака, асинхронно)
    //
    //Future<NewFeatureAccepted> createFeature(NewFeatureRequest newFeatureRequest) async
    test('test createFeature', () async {
      // TODO
    });

    //Future<FeatureInfo> getFeature(String code) async
    test('test getFeature', () async {
      // TODO
    });

    // Прогресс создания и расчёта нового признака
    //
    //Future<FeatureProgress> getFeatureRequest(String requestId) async
    test('test getFeatureRequest', () async {
      // TODO
    });

    //Future<BuiltList<FeatureInfo>> listFeatures() async
    test('test listFeatures', () async {
      // TODO
    });

  });
}
