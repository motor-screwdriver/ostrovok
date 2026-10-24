# odin_api.model.FactReview

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**action** | **String** |  | 
**unitId** | **String** |  | [optional] 
**expectedVersion** | **int** | version из FeatureValue; не совпало -> 409 | 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**text** | **String** | Исправление свободным текстом (разберёт агент) | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


