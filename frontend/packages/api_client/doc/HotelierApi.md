# odin_api.api.HotelierApi

## Load the API package
```dart
import 'package:odin_api/api.dart';
```

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**answerQuestion**](HotelierApi.md#answerquestion) | **POST** /api/v1/hotelier/questions/{question_id}/answer | 
[**getPassport**](HotelierApi.md#getpassport) | **GET** /api/v1/hotelier/{hotel_id}/passport | Паспорт отельера — готовность данных и упущенные запросы гостей
[**getQuestion**](HotelierApi.md#getquestion) | **GET** /api/v1/hotelier/questions/{question_id} | 
[**getRooms**](HotelierApi.md#getrooms) | **GET** /api/v1/hotelier/{hotel_id}/rooms | Стороны здания и номера на них (форма «номера по сторонам»)
[**listFacts**](HotelierApi.md#listfacts) | **GET** /api/v1/hotelier/{hotel_id}/facts | Что система знает об отеле
[**listHotelierHotels**](HotelierApi.md#listhotelierhotels) | **GET** /api/v1/hotelier/hotels | Отели для выбора в демо-кабинете (с числом открытых вопросов)
[**listQuestions**](HotelierApi.md#listquestions) | **GET** /api/v1/hotelier/{hotel_id}/questions | 
[**reviewFact**](HotelierApi.md#reviewfact) | **POST** /api/v1/hotelier/{hotel_id}/facts/{feature_code} | Отельер подтверждает или исправляет значение (становится наблюдением hotelier)
[**submitRooms**](HotelierApi.md#submitrooms) | **POST** /api/v1/hotelier/{hotel_id}/rooms | Отельер указывает номера всех сторон разом («501–510, 601–612»). Воркер (задача rooms_form) создаёт юниты-номера: каждый наследует значения своего фасада (вид — только с этажа, с которого он виден). Пустая сторона пропускается.


# **answerQuestion**
> HotelierQuestion answerQuestion(questionId, hotelierAnswer, xHotelierToken)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String questionId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final HotelierAnswer hotelierAnswer = ; // HotelierAnswer | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.answerQuestion(questionId, hotelierAnswer, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->answerQuestion: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **questionId** | **String**|  | 
 **hotelierAnswer** | [**HotelierAnswer**](HotelierAnswer.md)|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**HotelierQuestion**](HotelierQuestion.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getPassport**
> HotelierPassport getPassport(hotelId, xHotelierToken)

Паспорт отельера — готовность данных и упущенные запросы гостей

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.getPassport(hotelId, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->getPassport: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**HotelierPassport**](HotelierPassport.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getQuestion**
> HotelierQuestion getQuestion(questionId, xHotelierToken)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String questionId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.getQuestion(questionId, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->getQuestion: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **questionId** | **String**|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**HotelierQuestion**](HotelierQuestion.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getRooms**
> RoomSides getRooms(hotelId, xHotelierToken)

Стороны здания и номера на них (форма «номера по сторонам»)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.getRooms(hotelId, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->getRooms: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**RoomSides**](RoomSides.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listFacts**
> BuiltList<FeatureValueView> listFacts(hotelId, xHotelierToken)

Что система знает об отеле

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.listFacts(hotelId, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->listFacts: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**BuiltList&lt;FeatureValueView&gt;**](FeatureValueView.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listHotelierHotels**
> BuiltList<HotelierHotel> listHotelierHotels()

Отели для выбора в демо-кабинете (с числом открытых вопросов)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();

try {
    final response = api.listHotelierHotels();
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->listHotelierHotels: $e\n');
}
```

### Parameters
This endpoint does not need any parameter.

### Return type

[**BuiltList&lt;HotelierHotel&gt;**](HotelierHotel.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listQuestions**
> BuiltList<HotelierQuestion> listQuestions(hotelId, xHotelierToken, status)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET
final String status = status_example; // String | 

try {
    final response = api.listQuestions(hotelId, xHotelierToken, status);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->listQuestions: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 
 **status** | **String**|  | [optional] 

### Return type

[**BuiltList&lt;HotelierQuestion&gt;**](HotelierQuestion.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **reviewFact**
> Accepted reviewFact(hotelId, featureCode, factReview, xHotelierToken)

Отельер подтверждает или исправляет значение (становится наблюдением hotelier)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final String featureCode = featureCode_example; // String | 
final FactReview factReview = ; // FactReview | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.reviewFact(hotelId, featureCode, factReview, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->reviewFact: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **featureCode** | **String**|  | 
 **factReview** | [**FactReview**](FactReview.md)|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**Accepted**](Accepted.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **submitRooms**
> Accepted submitRooms(hotelId, roomsForm, xHotelierToken)

Отельер указывает номера всех сторон разом («501–510, 601–612»). Воркер (задача rooms_form) создаёт юниты-номера: каждый наследует значения своего фасада (вид — только с этажа, с которого он виден). Пустая сторона пропускается.

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getHotelierApi();
final String hotelId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 
final RoomsForm roomsForm = ; // RoomsForm | 
final String xHotelierToken = xHotelierToken_example; // String | Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET

try {
    final response = api.submitRooms(hotelId, roomsForm, xHotelierToken);
    print(response);
} catch on DioException (e) {
    print('Exception when calling HotelierApi->submitRooms: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **hotelId** | **String**|  | 
 **roomsForm** | [**RoomsForm**](RoomsForm.md)|  | 
 **xHotelierToken** | **String**| Токен из ссылки отельера (python -m odin_api hotelier-link <hotel_id>). Нужен, только если на сервере задан HOTELIER_TOKEN_SECRET | [optional] 

### Return type

[**Accepted**](Accepted.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

