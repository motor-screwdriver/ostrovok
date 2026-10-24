import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/providers.dart';

final hotelProvider = FutureProvider.family<HotelDetail, String>((ref, id) async {
  final r = await ref.watch(apiProvider).getHotelsApi().getHotel(hotelId: id);
  return r.data!;
});
