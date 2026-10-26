import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:odin_api/odin_api.dart';
import 'package:odin_app/api/errors.dart';
import 'package:odin_app/api/providers.dart';

/// Одна реплика диалога с агентом: вопрос гостя, ответ и факты, на которые он опирается.
class AgentTurn {
  const AgentTurn({
    required this.question,
    required this.answer,
    required this.generatedBy,
    required this.facts,
  });

  final String question;
  final String answer;

  /// llm | cassette | fallback — fallback отвечает по сохранённым данным без LLM.
  final HotelAskResponseGeneratedByEnum generatedBy;
  final List<AskedFact> facts;
}

class AgentChatState {
  const AgentChatState({this.turns = const [], this.loading = false, this.error});

  final List<AgentTurn> turns;
  final bool loading;
  final String? error;
}

/// Диалог с «агентом по отелю». История на сервере не хранится: клиент шлёт последние
/// реплики как контекст (history в запросе), сервер помнит их только на время ответа.
class AgentChat extends Notifier<AgentChatState> {
  AgentChat(this.hotelId);

  final String hotelId;
  static const _contextTurns = 3;

  @override
  AgentChatState build() => const AgentChatState();

  Future<void> ask(String question) async {
    final text = question.trim();
    if (text.isEmpty || state.loading) return;
    state = AgentChatState(turns: state.turns, loading: true);
    try {
      final r = (await _api(text)).data!;
      state = AgentChatState(
        turns: [
          ...state.turns,
          AgentTurn(
            question: text, // свой текст, не эхо сервера: гость видит ровно то, что спросил
            answer: r.answer,
            generatedBy: r.generatedBy,
            facts: r.facts.toList(),
          ),
        ],
      );
    } on Object catch (e) {
      state = AgentChatState(turns: state.turns, error: userMessage(e));
    }
  }

  Future<Response<HotelAskResponse>> _api(String text) => ref
      .read(apiProvider)
      .getHotelsApi()
      .askHotel(
        hotelId: hotelId,
        hotelAskRequest: HotelAskRequest(
          (b) => b
            ..question = text
            ..history.addAll(_history()),
        ),
      );

  Iterable<AskTurn> _history() => state.turns
      .take(_contextTurns)
      .map(
        (t) => AskTurn(
          (b) => b
            ..question = t.question
            ..answer = t.answer,
        ),
      );
}

final agentChatProvider = NotifierProvider.family<AgentChat, AgentChatState, String>(AgentChat.new);
