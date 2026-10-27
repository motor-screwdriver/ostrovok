# odin_api.api.HotelsApi

## Load the API package
```dart
import 'package:odin_api/api.dart';
```

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**askHotel**](HotelsApi.md#askhotel) | **POST** /api/v1/hotels/{hotel_id}/ask | Агент по отелю: ответ на вопрос гостя по фактам карточки (LLM, фолбэк на данные)
[**compareHotels**](HotelsApi.md#comparehotels) | **GET** /api/v1/compare | 
[**getHotel**](HotelsApi.md#gethotel) | **GET** /api/v1/hotels/{hotel_id} | 
[**getRoomRequest**](HotelsApi.md#getroomrequest) | **GET** /api/v1/hotels/{hotel_id}/room-request | Какой номер просить: сторона здания и этаж под пожелания + готовая просьба на ресепшен (EN/ES/RU)
[**listHotels**](HotelsApi.md#listhotels) | **GET** /api/v1/hotels | 
[**listObservations**](HotelsApi.md#listobservations) | **GET** /api/v1/hotels/{hotel_id}/observations | 


# **askHotel**
> HotelAskResponse askHotel(hotelId, hotelAskRequest)

Агент по отелю: ответ на вопрос гостя по фактам карточки (LLM, фолбэк на данные)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final HotelAskRequest hotelAskRequest = ; // HotelAskRequest | 

try {
    final response = api.askHotel(hotelId, hotelAskRequest);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->askHotel: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **hotelAskRequest** | [**HotelAskRequest**](HotelAskRequest.md)|  | 

### Return type

[**HotelAskResponse**](HotelAskResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **compareHotels**
> CompareResponse compareHotels(ids)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final String ids = ids_example; // String | 2–3 id отелей через запятую

try {
    final response = api.compareHotels(ids);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->compareHotels: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **ids** | **String**| 2–3 id отелей через запятую | 

### Return type

[**CompareResponse**](CompareResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getHotel**
> HotelDetail getHotel(hotelId)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 

try {
    final response = api.getHotel(hotelId);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->getHotel: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 

### Return type

[**HotelDetail**](HotelDetail.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getRoomRequest**
> RoomRequest getRoomRequest(hotelId, codes)

Какой номер просить: сторона здания и этаж под пожелания + готовая просьба на ресепшен (EN/ES/RU)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String codes = codes_example; // String | Коды признаков через запятую (sea_view, sunset_view, quiet_side, вид на ориентир…); пусто — все известные

try {
    final response = api.getRoomRequest(hotelId, codes);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->getRoomRequest: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **codes** | **String**| Коды признаков через запятую (sea_view, sunset_view, quiet_side, вид на ориентир…); пусто — все известные | [optional] 

### Return type

[**RoomRequest**](RoomRequest.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listHotels**
> BuiltList<HotelSummary> listHotels(limit, offset)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final int limit = 56; // int | 
final int offset = 56; // int | 

try {
    final response = api.listHotels(limit, offset);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->listHotels: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **limit** | **int**|  | [optional] [default to 100]
 **offset** | **int**|  | [optional] [default to 0]

### Return type

[**BuiltList&lt;HotelSummary&gt;**](HotelSummary.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listObservations**
> BuiltList<Observation> listObservations(hotelId, featureCode, limit, offset)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelsApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String featureCode = featureCode_example; // String | 
final int limit = 56; // int | 
final int offset = 56; // int | 

try {
    final response = api.listObservations(hotelId, featureCode, limit, offset);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelsApi->listObservations: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **featureCode** | **String**|  | [optional] 
 **limit** | **int**|  | [optional] [default to 500]
 **offset** | **int**|  | [optional] [default to 0]

### Return type

[**BuiltList&lt;Observation&gt;**](Observation.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

