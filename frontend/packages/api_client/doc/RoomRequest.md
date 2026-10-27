# odin_api.model.RoomRequest

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**available** | **bool** | false — ни одна сторона не подтверждает пожелания | 
**side** | **String** |  | 
**azimuthDeg** | **num** |  | 
**minFloor** | **int** | Этаж не ниже (0 — первый); null — этаж не важен | 
**wishes** | [**BuiltList&lt;RoomRequestWishesInner&gt;**](RoomRequestWishesInner.md) |  | 
**missing** | **BuiltList&lt;String&gt;** | Запрошенные признаки, которых у этой стороны нет или они не подтверждены | 
**texts** | **BuiltMap&lt;String, String&gt;** | Просьба на ресепшен: en, es, ru | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


