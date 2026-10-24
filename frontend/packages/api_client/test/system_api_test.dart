import 'package:test/test.dart';
import 'package:odin_api/odin_api.dart';


/// tests for SystemApi
void main() {
  final instance = OdinApi().getSystemApi();

  group(SystemApi, () {
    // Состояние сервиса и зависимостей
    //
    //Future<Health> getHealth() async
    test('test getHealth', () async {
      // TODO
    });

    // Состояние источников и MCP-серверов для индикатора деградации в UI
    //
    //Future<SystemStatus> getStatus() async
    test('test getStatus', () async {
      // TODO
    });

  });
}
