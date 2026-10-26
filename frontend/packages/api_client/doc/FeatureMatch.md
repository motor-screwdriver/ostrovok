# odin_api.model.FeatureMatch

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**featureCode** | **String** |  | 
**title** | **String** |  | 
**status** | **String** |  | 
**required_** | **bool** | true для must-условий | [optional] 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**details** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) |  | [optional] 
**unit** | **String** | Единицы значения | [optional] 
**confidence** | **num** |  | 
**unitId** | **String** |  | [optional] 
**unitLabel** | **String** | Например: западный фасад, с 5-го этажа | [optional] 
**observationIds** | **BuiltList&lt;String&gt;** |  | 
**parts** | [**BuiltList&lt;ScenarioPart&gt;**](ScenarioPart.md) | Части составного признака-сценария с лучшими юнитами этого отеля | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


