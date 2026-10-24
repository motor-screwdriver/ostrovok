# odin_api.model.Observation

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **String** |  | 
**unitId** | **String** |  | 
**featureCode** | **String** |  | 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**details** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) |  | [optional] 
**source_** | **String** |  | 
**sourceVersion** | **String** |  | 
**method** | **String** |  | 
**confidence** | **num** |  | 
**evidence** | [**JsonObject**](JsonObject.md) |  | 
**observedAt** | [**DateTime**](DateTime.md) |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


