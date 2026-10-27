# odin_api.model.SearchResult

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**hotel** | [**HotelSummary**](HotelSummary.md) |  | 
**score** | **num** |  | 
**matchedCount** | **int** |  | [optional] 
**totalConditions** | **int** |  | [optional] 
**independentlyVerifiedCount** | **int** |  | [optional] 
**matches** | [**BuiltList&lt;FeatureMatch&gt;**](FeatureMatch.md) |  | 
**attention** | [**BuiltList&lt;AttentionWarning&gt;**](AttentionWarning.md) | Известный дискомфорт (стройка, шум квартала) — честно предупреждаем в карточке | [optional] 
**explanation** | [**Explanation**](Explanation.md) |  | 
**rooms** | [**SearchResultRooms**](SearchResultRooms.md) |  | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


