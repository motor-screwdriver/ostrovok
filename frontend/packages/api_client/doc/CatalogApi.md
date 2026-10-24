# odin_api.api.CatalogApi

## Load the API package
```dart
import 'package:odin_api/api.dart';
```

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**createFeature**](CatalogApi.md#createfeature) | **POST** /api/v1/catalog/features | Новый признак из текстового описания (агент нового признака, асинхронно)
[**getFeature**](CatalogApi.md#getfeature) | **GET** /api/v1/catalog/features/{code} | 
[**getFeatureRequest**](CatalogApi.md#getfeaturerequest) | **GET** /api/v1/catalog/requests/{request_id} | Прогресс создания и расчёта нового признака
[**listFeatures**](CatalogApi.md#listfeatures) | **GET** /api/v1/catalog/features | 


# **createFeature**
> NewFeatureAccepted createFeature(newFeatureRequest)

Новый признак из текстового описания (агент нового признака, асинхронно)

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getCatalogApi();
final NewFeatureRequest newFeatureRequest = ; // NewFeatureRequest | 

try {
    final response = api.createFeature(newFeatureRequest);
    print(response);
} catch on DioException (e) {
    print('Exception when calling CatalogApi->createFeature: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **newFeatureRequest** | [**NewFeatureRequest**](NewFeatureRequest.md)|  | 

### Return type

[**NewFeatureAccepted**](NewFeatureAccepted.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getFeature**
> FeatureInfo getFeature(code)



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getCatalogApi();
final String code = code_example; // String | 

try {
    final response = api.getFeature(code);
    print(response);
} catch on DioException (e) {
    print('Exception when calling CatalogApi->getFeature: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **code** | **String**|  | 

### Return type

[**FeatureInfo**](FeatureInfo.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getFeatureRequest**
> FeatureProgress getFeatureRequest(requestId)

Прогресс создания и расчёта нового признака

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getCatalogApi();
final String requestId = requestId_example; // String | 

try {
    final response = api.getFeatureRequest(requestId);
    print(response);
} catch on DioException (e) {
    print('Exception when calling CatalogApi->getFeatureRequest: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **requestId** | **String**|  | 

### Return type

[**FeatureProgress**](FeatureProgress.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listFeatures**
> BuiltList<FeatureInfo> listFeatures()



### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getCatalogApi();

try {
    final response = api.listFeatures();
    print(response);
} catch on DioException (e) {
    print('Exception when calling CatalogApi->listFeatures: $e\n');
}
```

### Parameters
This endpoint does not need any parameter.

### Return type

[**BuiltList&lt;FeatureInfo&gt;**](FeatureInfo.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

