# odin_api.model.FeatureSpec

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **String** |  | 
**titleRu** | **String** |  | 
**descriptionRu** | **String** | Естественный язык — его читает агент сбора | 
**group** | **String** |  | 
**valueSchema** | [**FeatureSpecValueSchema**](FeatureSpecValueSchema.md) |  | 
**level** | **String** |  | 
**ttlDays** | **int** |  | 
**toolHints** | [**BuiltList&lt;FeatureSpecToolHintsInner&gt;**](FeatureSpecToolHintsInner.md) |  | [optional] 
**askHotelier** | [**FeatureSpecAskHotelier**](FeatureSpecAskHotelier.md) |  | [optional] 
**compositeOf** | **BuiltList&lt;String&gt;** |  | [optional] 
**query** | [**FeatureSpecQuery**](FeatureSpecQuery.md) |  | [optional] 
**attention** | **bool** | Дискомфорт: показываем в «Что стоит знать», даже если не спрашивали | [optional] [default to false]
**status** | **String** |  | [optional] [default to 'stable']
**createdBy** | **String** |  | [optional] [default to 'seed']
**version** | **int** |  | [optional] [default to 1]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


