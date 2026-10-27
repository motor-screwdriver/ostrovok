// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'serializers.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

Serializers _$serializers = (Serializers().toBuilder()
      ..add($FeatureValue.serializer)
      ..add(Accepted.serializer)
      ..add(AcceptedStatusEnum.serializer)
      ..add(AskTurn.serializer)
      ..add(AskedFact.serializer)
      ..add(AskedFactStatusEnum.serializer)
      ..add(AttentionWarning.serializer)
      ..add(ChatQuestion.serializer)
      ..add(CompareResponse.serializer)
      ..add(CompareRow.serializer)
      ..add(CompareRowCellsInner.serializer)
      ..add(CompareRowCellsInnerStatusEnum.serializer)
      ..add(Condition.serializer)
      ..add(ConditionOpEnum.serializer)
      ..add(Conflict.serializer)
      ..add(ConflictValue.serializer)
      ..add(Error.serializer)
      ..add(ErrorError.serializer)
      ..add(Explanation.serializer)
      ..add(ExplanationGeneratedByEnum.serializer)
      ..add(ExplanationSentence.serializer)
      ..add(FactReview.serializer)
      ..add(FactReviewActionEnum.serializer)
      ..add(FeatureInfo.serializer)
      ..add(FeatureInfoCoverage.serializer)
      ..add(FeatureMatch.serializer)
      ..add(FeatureMatchStatusEnum.serializer)
      ..add(FeatureProgress.serializer)
      ..add(FeatureProgressStatusEnum.serializer)
      ..add(FeatureSpec.serializer)
      ..add(FeatureSpecAskHotelier.serializer)
      ..add(FeatureSpecCreatedByEnum.serializer)
      ..add(FeatureSpecGroupEnum.serializer)
      ..add(FeatureSpecLevelEnum.serializer)
      ..add(FeatureSpecQuery.serializer)
      ..add(FeatureSpecQueryDefaultOpEnum.serializer)
      ..add(FeatureSpecQueryDefaultValue.serializer)
      ..add(FeatureSpecQueryNegationOpEnum.serializer)
      ..add(FeatureSpecStatusEnum.serializer)
      ..add(FeatureSpecToolHintsInner.serializer)
      ..add(FeatureSpecToolHintsInnerIfNone.serializer)
      ..add(FeatureSpecToolHintsInnerIfNoneValue.serializer)
      ..add(FeatureSpecValueSchema.serializer)
      ..add(FeatureSpecValueSchemaTypeEnum.serializer)
      ..add(FeatureValueStatusEnum.serializer)
      ..add(FeatureValueView.serializer)
      ..add(Health.serializer)
      ..add(HealthDepsEnum.serializer)
      ..add(HealthStatusEnum.serializer)
      ..add(HotelAskRequest.serializer)
      ..add(HotelAskResponse.serializer)
      ..add(HotelAskResponseGeneratedByEnum.serializer)
      ..add(HotelDetail.serializer)
      ..add(HotelSummary.serializer)
      ..add(HotelierAnswer.serializer)
      ..add(HotelierHotel.serializer)
      ..add(HotelierPassport.serializer)
      ..add(HotelierPassportReadiness.serializer)
      ..add(HotelierQuestion.serializer)
      ..add(HotelierQuestionAnsweredByEnum.serializer)
      ..add(HotelierQuestionReasonEnum.serializer)
      ..add(HotelierQuestionStatusEnum.serializer)
      ..add(Location.serializer)
      ..add(LocationKindEnum.serializer)
      ..add(Media.serializer)
      ..add(MissedQuery.serializer)
      ..add(ModelEvidence.serializer)
      ..add(NewFeatureAccepted.serializer)
      ..add(NewFeatureRequest.serializer)
      ..add(Observation.serializer)
      ..add(ObservationMethodEnum.serializer)
      ..add(ParsedQuery.serializer)
      ..add(ParsedQueryParsedByEnum.serializer)
      ..add(PendingFeature.serializer)
      ..add(PendingFeatureStatusEnum.serializer)
      ..add(Reel.serializer)
      ..add(ReelsResponse.serializer)
      ..add(RoomRequest.serializer)
      ..add(RoomRequestSideEnum.serializer)
      ..add(RoomRequestWishesInner.serializer)
      ..add(RoomSides.serializer)
      ..add(RoomSidesSidesInner.serializer)
      ..add(RoomsForm.serializer)
      ..add(RoomsFormSidesInner.serializer)
      ..add(RoomsFormSidesInnerFacadeSideEnum.serializer)
      ..add(ScenarioPart.serializer)
      ..add(ScenarioPartStatusEnum.serializer)
      ..add(SearchRequest.serializer)
      ..add(SearchResponse.serializer)
      ..add(SearchResult.serializer)
      ..add(SearchResultRooms.serializer)
      ..add(SystemStatus.serializer)
      ..add(SystemStatusComponentsInner.serializer)
      ..add(SystemStatusComponentsInnerKindEnum.serializer)
      ..add(SystemStatusComponentsInnerStatusEnum.serializer)
      ..add(SystemStatusLlmModeEnum.serializer)
      ..add(Unit.serializer)
      ..add(UnitFacadeSideEnum.serializer)
      ..add(UnitFilter.serializer)
      ..add(UnitFilterSidesEnum.serializer)
      ..add(UnitLevelEnum.serializer)
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(AskTurn)]),
          () => ListBuilder<AskTurn>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(AskedFact)]),
          () => ListBuilder<AskedFact>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(CompareRowCellsInner)]),
          () => ListBuilder<CompareRowCellsInner>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Condition)]),
          () => ListBuilder<Condition>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Condition)]),
          () => ListBuilder<Condition>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(ConflictValue)]),
          () => ListBuilder<ConflictValue>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(ExplanationSentence)]),
          () => ListBuilder<ExplanationSentence>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(FeatureMatch)]),
          () => ListBuilder<FeatureMatch>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(AttentionWarning)]),
          () => ListBuilder<AttentionWarning>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(FeatureMatch)]),
          () => ListBuilder<FeatureMatch>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(AttentionWarning)]),
          () => ListBuilder<AttentionWarning>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Media)]),
          () => ListBuilder<Media>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(FeatureSpecToolHintsInner)]),
          () => ListBuilder<FeatureSpecToolHintsInner>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(HotelSummary)]),
          () => ListBuilder<HotelSummary>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(CompareRow)]),
          () => ListBuilder<CompareRow>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(MissedQuery)]),
          () => ListBuilder<MissedQuery>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(ChatQuestion)]),
          () => ListBuilder<ChatQuestion>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Observation)]),
          () => ListBuilder<Observation>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Reel)]),
          () => ListBuilder<Reel>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(SearchResult)]),
          () => ListBuilder<SearchResult>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(PendingFeature)]),
          () => ListBuilder<PendingFeature>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(RoomRequestWishesInner)]),
          () => ListBuilder<RoomRequestWishesInner>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(
              BuiltMap, const [const FullType(String), const FullType(String)]),
          () => MapBuilder<String, String>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(RoomSidesSidesInner)]),
          () => ListBuilder<RoomSidesSidesInner>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(RoomsFormSidesInner)]),
          () => ListBuilder<RoomsFormSidesInner>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(SearchResult)]),
          () => ListBuilder<SearchResult>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(SearchResult)]),
          () => ListBuilder<SearchResult>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(PendingFeature)]),
          () => ListBuilder<PendingFeature>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(SystemStatusComponentsInner)]),
          () => ListBuilder<SystemStatusComponentsInner>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Unit)]),
          () => ListBuilder<Unit>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(FeatureValueView)]),
          () => ListBuilder<FeatureValueView>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(Media)]),
          () => ListBuilder<Media>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [
            const FullType(BuiltMap, const [
              const FullType(String),
              const FullType.nullable(JsonObject)
            ])
          ]),
          () => ListBuilder<BuiltMap<String, JsonObject?>>())
      ..addBuilderFactory(
          const FullType(
              BuiltList, const [const FullType(UnitFilterSidesEnum)]),
          () => ListBuilder<UnitFilterSidesEnum>())
      ..addBuilderFactory(
          const FullType(BuiltMap,
              const [const FullType(String), const FullType(HealthDepsEnum)]),
          () => MapBuilder<String, HealthDepsEnum>())
      ..addBuilderFactory(
          const FullType(
              BuiltMap, const [const FullType(String), const FullType(String)]),
          () => MapBuilder<String, String>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(String)]),
          () => ListBuilder<String>())
      ..addBuilderFactory(
          const FullType(BuiltList, const [const FullType(ScenarioPart)]),
          () => ListBuilder<ScenarioPart>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(
              BuiltMap, const [const FullType(String), const FullType(String)]),
          () => MapBuilder<String, String>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>())
      ..addBuilderFactory(
          const FullType(BuiltMap, const [
            const FullType(String),
            const FullType.nullable(JsonObject)
          ]),
          () => MapBuilder<String, JsonObject?>()))
    .build();

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
