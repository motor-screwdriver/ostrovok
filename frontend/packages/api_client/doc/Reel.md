# odin_api.model.Reel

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
**attention** | [**BuiltList&lt;AttentionWarning&gt;**](AttentionWarning.md) | Известный дискомфорт (стройка, шум квартала) — те же предупреждания, что в выдаче | [optional] 
**explanation** | [**Explanation**](Explanation.md) |  | 
**videoUrl** | **String** | Короткое видео отеля; null — интерфейс показывает слайдшоу из photos | 
**photos** | [**BuiltList&lt;Media&gt;**](Media.md) | До 10 фотографий для слайдшоу, когда видео нет | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


