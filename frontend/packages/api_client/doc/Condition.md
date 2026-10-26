# odin_api.model.Condition

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**featureCode** | **String** |  | 
**op** | **String** |  | 
**value** | [**JsonObject**](.md) | Скаляр значения признака (bool | number | string) или null | [optional] 
**detail** | **String** | Сравнивать не скаляр, а details[detail] (напр. pets_allowed.max_weight_kg >= 10) | [optional] 
**values** | **BuiltList&lt;String&gt;** | Для op=in | [optional] 
**sourceText** | **String** | Фрагмент запроса, из которого взято условие | [optional] 
**hard** | **bool** | Явное жёсткое ограничение; остальные must влияют на важность | [optional] [default to false]
**group** | **String** | Группа альтернатив («бассейн или завтрак»): условия с одним group (в одном списке must/nice) — достаточно выполнить любое. Старые клиенты без поддержки читают их как обычные условия. | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


