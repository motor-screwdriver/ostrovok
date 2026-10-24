# odin_api.model.FeatureSpecToolHintsInner

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**tool** | **String** | server.tool из contracts/mcp-tools.yaml, напр. geo.nearest | 
**args** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) | Параметры; {unit_id}, {hotel_id} подставляются | [optional] 
**valuePath** | **String** | Путь к скаляру в ответе, напр. result.distance_m | 
**detailsPaths** | **BuiltMap&lt;String, String&gt;** | Поля details из ответа | [optional] 
**transform** | **String** | Имя детерминированного преобразования, напр. lte:500 | [optional] 
**ifNone** | [**FeatureSpecToolHintsInnerIfNone**](FeatureSpecToolHintsInnerIfNone.md) |  | [optional] 
**note** | **String** |  | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


