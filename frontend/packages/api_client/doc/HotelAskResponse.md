# odin_api.model.HotelAskResponse

## Load the model package
```dart
import 'package:odin_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**hotelId** | **String** |  | 
**question** | **String** |  | 
**answer** | **String** | 1-3 предложения по-русски только по фактам отеля | 
**generatedBy** | **String** | fallback — детерминированный ответ по данным | 
**facts** | [**BuiltList&lt;AskedFact&gt;**](AskedFact.md) | Факты карточки, на которые опирается ответ | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


