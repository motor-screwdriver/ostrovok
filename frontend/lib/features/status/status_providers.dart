import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';

/// Состояние источников и MCP для индикатора деградации. Обновляется по нажатию.
final statusProvider = FutureProvider<SystemStatus>((ref) async {
  final r = await ref.watch(apiProvider).getSystemApi().getStatus();
  return r.data!;
});
