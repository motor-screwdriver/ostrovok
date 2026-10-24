# odin_api.model.ParsedQuery

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**must** | [**BuiltList&lt;Condition&gt;**](Condition.md) |  | 
**nice** | [**BuiltList&lt;Condition&gt;**](Condition.md) |  | 
**location** | **String** | Код района/квартала из /locations | [optional] 
**unmapped** | **BuiltList&lt;String&gt;** | Части запроса, которые не легли в каталог | 
**unitFilter** | [**UnitFilter**](UnitFilter.md) | Ограничение на юниты для признаков уровня фасада: «с 5 этажа, западная сторона». Нумерация этажей — как в Unit.floor_from/floor_to (0 — первый уровень над улицей) | [optional] 
**parsedBy** | **String** |  | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


