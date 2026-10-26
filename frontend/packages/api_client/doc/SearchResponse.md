# odin_api.model.SearchResponse

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**queryId** | **String** |  | 
**query** | **String** |  | 
**parsed** | [**ParsedQuery**](ParsedQuery.md) |  | 
**results** | [**BuiltList&lt;SearchResult&gt;**](SearchResult.md) |  | 
**needsVerification** | [**BuiltList&lt;SearchResult&gt;**](SearchResult.md) | Нет совпавших условий либо ещё не проверен явный жёсткий фильтр; отдельная группа | [optional] 
**pendingFeatures** | [**BuiltList&lt;PendingFeature&gt;**](PendingFeature.md) |  | 
**degraded** | **BuiltList&lt;String&gt;** | Что работало в деградации (llm, mcp:noise, ...) | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


