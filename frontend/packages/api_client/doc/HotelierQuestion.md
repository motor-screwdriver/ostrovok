# odin_api.model.HotelierQuestion

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **String** |  | 
**hotelId** | **String** |  | 
**featureCode** | **String** |  | 
**featureTitle** | **String** |  | [optional] 
**unitId** | **String** |  | [optional] 
**unitLabel** | **String** | Подпись юнита: «северо-западный фасад», «весь отель» | [optional] 
**reason** | **String** |  | 
**demand** | **int** | Сколько поисков за 30 дней спрашивали этот признак, когда отель был в выдаче; список вопросов — по убыванию | [optional] 
**question** | **String** |  | 
**context** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) |  | [optional] 
**status** | **String** |  | 
**answerText** | **String** |  | [optional] 
**parsed** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) | Как агент разложил ответ: {understood, value, details, fields, note} | [optional] 
**answeredBy** | **String** |  | [optional] 
**createdAt** | [**DateTime**](DateTime.md) |  | 
**answeredAt** | [**DateTime**](DateTime.md) |  | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


