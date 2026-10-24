# odin_api.api.SystemApi

## Load the API package
```dart
import 'package:odin_api/api.dart';
```

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getHealth**](SystemApi.md#gethealth) | **GET** /health | Состояние сервиса и зависимостей
[**getStatus**](SystemApi.md#getstatus) | **GET** /api/v1/status | Состояние источников и MCP-серверов для индикатора деградации в UI


# **getHealth**
> Health getHealth()

Состояние сервиса и зависимостей

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSystemApi();

try {
    final response = api.getHealth();
    print(response);
} catch on DioException (e) {
    print('Exception when calling SystemApi->getHealth: $e\n');
}
```

### Parameters
This endpoint does not need any parameter.

### Return type

[**Health**](Health.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getStatus**
> SystemStatus getStatus()

Состояние источников и MCP-серверов для индикатора деградации в UI

### Example
```dart
import 'package:odin_api/api.dart';

final api = OdinApi().getSystemApi();

try {
    final response = api.getStatus();
    print(response);
} catch on DioException (e) {
    print('Exception when calling SystemApi->getStatus: $e\n');
}
```

### Parameters
This endpoint does not need any parameter.

### Return type

[**SystemStatus**](SystemStatus.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

