// Лист доказательства слоя карты: источник, дата, уверенность и параметры расчёта.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:odin_app/features/hotel/evidence_geometry.dart';
import 'package:odin_app/features/hotel/evidence_sheet.dart';

void main() {
  testWidgets('test_evidence_sheet_shows_source_date_and_params', (tester) async {
    final ref = EvidenceRef(
      tool: 'view.visibility',
      source: 'dsm_view',
      confidence: 0.82,
      observedAt: DateTime.utc(2026, 10, 20),
      params: const {'sector_deg': 60, 'facade_azimuth': 135.0, 'max_ray_m': 5000.0},
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: EvidenceSheet(title: 'Вид на море', ref: ref),
        ),
      ),
    );

    expect(find.text('Вид на море'), findsOneWidget);
    expect(find.textContaining('Модель высот зданий'), findsOneWidget); // sourceLabel(dsm_view)
    expect(find.textContaining('проверено 20 окт 2026'), findsOneWidget);
    expect(find.text('Инструмент'), findsOneWidget);
    expect(find.text('view.visibility'), findsOneWidget);
    expect(find.text('ширина сектора, °'), findsOneWidget); // человекочитаемый ключ параметра
  });

  testWidgets('test_evidence_sheet_without_ref_says_so', (tester) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(body: EvidenceSheet(title: 'Шум фасада ночью', ref: null)),
      ),
    );

    expect(find.text('Шум фасада ночью'), findsOneWidget);
    expect(find.textContaining('нет сохранённых параметров'), findsOneWidget);
  });
}
