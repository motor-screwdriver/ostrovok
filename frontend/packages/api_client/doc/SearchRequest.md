# odin_api.model.SearchRequest

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**query** | **String** |  | 
**limit** | **int** |  | [optional] [default to 15]
**dateFrom** | [**Date**](Date.md) | Даты поездки. Влияют на «события рядом» (считаются на даты через MCP для лучших кандидатов; при сбое MCP — сохранённое значение и degraded mcp:city) и на сезонные признаки (море, закат, климат по месяцам поездки). Одна дата — поездка на один день. | [optional] 
**dateTo** | [**Date**](Date.md) |  | [optional] 
**createMissingFeatures** | **bool** | false (по умолчанию) — непонятые части запроса возвращаются в pending_features со статусом proposed как предложение создать признак (создание — POST /features/request). true — поиск сам ставит задачи агенту нового признака. | [optional] [default to false]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


