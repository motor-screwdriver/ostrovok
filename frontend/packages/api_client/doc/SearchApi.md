# odin_api.api.SearchApi

## Load the API package
```dart
import 'package:odin_api/api.dart';
```

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**listLocations**](SearchApi.md#listlocations) | **GET** /api/v1/locations | Районы и кварталы региона (enum для Query Understanding)
[**refreshSearch**](SearchApi.md#refreshsearch) | **GET** /api/v1/search/{query_id} | Обновление выдачи в течение 10 минут без QU, MCP и постановки задач
[**search**](SearchApi.md#search) | **POST** /api/v1/search | Поиск свободным текстом
[**searchReels**](SearchApi.md#searchreels) | **POST** /api/v1/search/reels | Выдача для ленты (рилсов)


# **listLocations**
> BuiltList<Location> listLocations()

Районы и кварталы региона (enum для Query Understanding)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSearchApi();

try {
    final response = api.listLocations();
    print(response);
} catch on DioException (e) {
    print('Exception when calling SearchApi->listLocations: $e\n');
}
```

### Parameters
This endpoint does not need any parameter.

### Return type

[**BuiltList&lt;Location&gt;**](Location.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **refreshSearch**
> SearchResponse refreshSearch(queryId)

Обновление выдачи в течение 10 минут без QU, MCP и постановки задач

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSearchApi();
final String queryId = 38400000-8cf0-11bd-b23e-10b96e4ef00d; // String | 

try {
    final response = api.refreshSearch(queryId);
    print(response);
} catch on DioException (e) {
    print('Exception when calling SearchApi->refreshSearch: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **queryId** | **String**|  | 

### Return type

[**SearchResponse**](SearchResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **search**
> SearchResponse search(searchRequest)

Поиск свободным текстом

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSearchApi();
final SearchRequest searchRequest = ; // SearchRequest | 

try {
    final response = api.search(searchRequest);
    print(response);
} catch on DioException (e) {
    print('Exception when calling SearchApi->search: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **searchRequest** | [**SearchRequest**](SearchRequest.md)|  | 

### Return type

[**SearchResponse**](SearchResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **searchReels**
> ReelsResponse searchReels(searchRequest)

Выдача для ленты (рилсов)

Тот же поиск свободным текстом, но каждый отель несёт медиа: короткое видео (когда оно есть) или до 10 фотографий для слайдшоу.

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSearchApi();
final SearchRequest searchRequest = ; // SearchRequest | 

try {
    final response = api.searchReels(searchRequest);
    print(response);
} catch on DioException (e) {
    print('Exception when calling SearchApi->searchReels: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **searchRequest** | [**SearchRequest**](SearchRequest.md)|  | 

### Return type

[**ReelsResponse**](ReelsResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

