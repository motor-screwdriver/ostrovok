# odin_api.model.FeatureSpecValueSchema

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**type** | **String** |  | 
**unit** | **String** | Единицы: m, min, dB, µg/m3, °C, floors, ... | [optional] 
**enumValues** | **BuiltList&lt;String&gt;** |  | [optional] 
**tolerance** | **num** | Допустимое расхождение источников (для чисел) | [optional] [default to 0]
**higherIsBetter** | **bool** |  | [optional] 
**detailsSchema** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) | JSON Schema для details | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


