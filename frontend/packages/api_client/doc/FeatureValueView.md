# odin_api.model.FeatureValueView

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**unitId** | **String** |  | 
**featureCode** | **String** |  | 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**details** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) |  | [optional] 
**confidence** | **num** |  | 
**status** | **String** |  | 
**hasConflict** | **bool** |  | 
**conflict** | [**Conflict**](Conflict.md) |  | [optional] 
**observationIds** | **BuiltList&lt;String&gt;** |  | 
**nextCheckAt** | [**DateTime**](DateTime.md) |  | [optional] 
**version** | **int** |  | 
**updatedAt** | [**DateTime**](DateTime.md) |  | [optional] 
**title** | **String** |  | 
**group** | **String** |  | 
**level** | **String** |  | 
**valueUnit** | **String** |  | [optional] 
**higherIsBetter** | **bool** | Какое значение лучше для гостя (true — больше/«да»); null — не определено | [optional] 
**unitLabel** | **String** |  | 
**observations** | [**BuiltList&lt;Observation&gt;**](Observation.md) |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


