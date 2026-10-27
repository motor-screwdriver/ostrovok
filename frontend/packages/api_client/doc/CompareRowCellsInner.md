# odin_api.model.CompareRowCellsInner

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**hotelId** | **String** |  | 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**details** | [**BuiltMap&lt;String, JsonObject&gt;**](JsonObject.md) |  | [optional] 
**status** | **String** |  | 
**confidence** | **num** |  | 
**unitLabel** | **String** |  | [optional] 
**unitsTotal** | **int** | Булев признак по нескольким юнитам: сколько юнитов всего | [optional] 
**unitsPositive** | **int** | Из них со значением true («2 из 4 сторон») | [optional] 
**roomsTotal** | **int** | Булев признак у номеров отеля: сколько номеров известно | [optional] 
**roomsPositive** | **String** | Номера со значением true диапазонами («501–510») | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


