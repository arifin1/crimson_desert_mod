# Crimson Desert game data parameters (2.06)

Every static-info table in the game archives (game version 2.06), with field names from the community schema (CrimsonDesertModdingTools). Tables marked *DLC* also have a `.dlc_01` copy that overrides the base table. The fields `key`, `stringKey` and `isBlocked` appear in every table and are left out.

**actionpointinfo** (3): levelActionPointInfo, actionYaw, actionPosition

**actionrestrictionorderinfo** (15): ignoreThrow, ignoreCatch, delayKnockOut, delayDeadFatal, useAutoAttackThrow, useRandomHitDir, additiveSkill, endAiEventHash, startAiEventHash, actionRestrictionType, order, skillInfo, registTypeStatus, aiEventTagNameHash, spawnActionList

**aiactionattributeinfo** (1): passiveSkillKeyList

**aidialogstringinfo** *DLC* (8): characterThreatData, aiDialogStringInfoType, characterGroupInfoList, isOverrideData, aiDialogTypeInfo, regionInfo, isOnce, aiDialogTextList

**aidialogtypeinfo** (4): isPlayerSubtitle, limitDistance, blockByQuestDialogMust, isShowSubtitle

**aieventtableinfo** (9): eventDelayType, eventType, isTargetMustExist, isSequencerInterruptEvent, isMustHandled, delegateEventHandler, showName, allowTypeFlag, reactionLevel

**aimovespeedinfo** (1): aiMoveSpeedDataList

**allygroupinfo** (9): addOnAllyGroupList, interestingCondition, interestingOrderList, killerDetectionTime, relationTypeList, isWild, applyReporting, isIntruder, isMainAllyGroup

**autospawnfilterinfo** (1): shareValueIndex

**bitmapposition** *DLC* (7): scalePerPixel, centerPosition, maxUsingHeight, values, scaleType, boundaryPositionMax, boundaryPositionMin

**board** *DLC* (2): boardDataGroupList, boardDataList

**breakableobjectinfo** (5): useGroupSpawnByImpulse, minImpulseDamage, breakingImpulseDamage, isBreakToVandalism, breakableHp

**buffinfo** *DLC* (10): buffDataList, maxLevel, minLevel, buffLevelCalculateType, sequencerFileName, uiComponentName, uiTemplateName, isUseSkillInfoPatternDescription, elementalStatusInfo, useCountingByGlobalTimer

**categorygroupinfo** (1): list

**categoryinfo** (3): subCategoryIndex, middleCategoryIndex, mainCategoryIndex

**characterappearanceindexinfo** *DLC* (4): characterEditName, characterScale, appearanceName, characterInfo

**characterchange** (1): characterChangeFilter

**charactergroupinfo** *DLC* (12): groupFactionList, groupAllyGroupList, stopAnimConstraintDead, groupJobInfoList, characterInfoList, groupName, groupTribeList, groupGenderList, groupAgeList, groupRegionInfoList, groupTierList, groupWeaponTypeList

**characterinfo** *DLC* (161): ownedMercenaryCharacterInfo, mercenaryHireMessage, playerIndex, spawnFixType, isRemoteCatchable, isCatchable, isAttackable, isAttackThrowable, tribeEffectHash, tribeInfoWrapper, aiScriptPathHash, characterTribeAndGenderString, playerTargetableType, aiScriptPathFocusHash, mercenaryInfo, gender, appearanceName, characterGamePlayDataName, skeletonName, characterPrefabPath, shareValueNameHash, skeletonVariationName, memo, projectileInfoPackage, callMercenaryCoolTime, vehicleInfo, mercenaryCoolTimeType, callMercenarySpawnDuration, factionInfo, childVehicleList, lowerActionChartPackageGroupName, upperActionChartPackageGroupName, uiIconPath, characterDesc, characterEditName, category, nonePlayerSubType, spawnActorType, npcInfo, equipInfo, characterName, detectInfo, visioningData, personalityType, maxAggroCount, characterRegionInfoList, characterTier, characterWeaponType, characterAge, characterType, battleOrderType, mapIconDisplayType, uiMapTextureInfo, knowledgeObtainType, knowledgeInfo, characterGroupInfoList, inspectDataList, aliveSkillInfoList, skillInfoByReviveList, interactionInfoList, playerSkillInfoList, defaultActionActionIndex, interactionDistance, characterWeight, defaultShareValueIndex, ignoreWaterFall, refillHPWhenCooltimeEnd, enableDockingGimmickAutoWallUp, isCreatableDetectIcon, uiPortraitPath, vanishTickCount, skillInfoBySpawnList, symbolImage, isTerrainCharacter, ignoreTriggerRegion, isWallSwingable, isMapIconAlwaysShow, isClimbable, isItemSocketContents, allowFarAttackTarget, isEnableFriendly, isEquipDropable, invincibility, isEditorUsableAppearance, isEditorUsable, isVisibleWhenDetectModeOnly, disableFootStepOptimize, isGhost, obstacleDisableByDead, isRandomAppearance_IgnoreScale, isRandomAppearance, isHirable, isRandomCharacter, sendKillEventOnDead, useLargeSplineCurve, isHudHpEnabled, isShowHpWhenFocusActor, isUnique, isAggroTargetable, isLookable, isPushable, isUseScheduleInfo_Dev, isLogoutAtLooted, isSealable, isGlobalSchedule, grownTargetKeyList, catchSpawnData, statusGroupInfo, grownLevel, detectableGimmickTagNameHashList, characterLevelDataList, elementalMaterialInfoList, mercenaryDetectableGimmickTagHashList, breakableObjectInfo, characterScale, miniGameParam, weakPointEffectDataList, jobInfo, bulletItem, isFarmAnimal, baseMaterialKeyOverride, forceFieldTargetType, weatherWeight, attackByCollisionInfoListKey, additionalPartsDataList, detectReactionOverrideList, interactionUIDistanceLv, gamePlayObjectShareData, stageInfoForNpcShopList, characterInteractionOverrideDataList, dockingChildEventList, bumpTypeHash, characterCollisionType, characterThreatDialogInfo, characterFriendlyItemDataList, trapFoodData, aiDialogOverrideList, terrainRegionAutoSpawnInfo, wantedPriceList, convertItemInfo, terrainRegionSpawnPerCount, inventoryInfoList, pathTrailType, dockingChildDataList, pathFindTableName, farmBreedingCoolTime, farmBreedingResultList, isRewardDropRollByCreateActor, characterRewardDataList, equipItemInfoList, mercenaryDropInfoList, priceList, minigameSeedList, interactionCategoryGroupInfo, dialogVoiceInfo, allyGroupInfo, detectReactionInfo, ownerFollowType, characterPauseType, farmBreedingTargetList, farmDropInfoList

**conditioninfo** *DLC* (3): originalString, gameCondition, parserType

**crafttoolgroupinfo** (3): craftToolInfoList, ignoreReduceMaterialCountBuff, craftToolType

**crafttoolinfo** (3): craftToolGroupInfo, ingredientsItemGroupInfo, failItem

**detectinfo** (4): isDetectableAttachedDocking, decreaseValuePerSec, detectSenseData, targetLostDistance

**detectreactioninfo** (4): reactionTable, strongBuffReactionType, buffReactionType, playerSensibleReactionType

**dialogvoiceinfo** (10): footStepGroundSoundOffset, footStepLandSoundOffset, jobInfoList, soundEvent, footStepCrouchSoundEvent, footStepSoundEvent, footStepGroundSoundEvent, footStepLandSoundEvent, footStepCrouchSoundOffset, footStepSoundOffset

**dropsetinfo** *DLC* (9): dropTagNameHash, dropConditionString, neeSlotCount, list, totalDropRate, needWeight, originalString, dropRollCount, dropRollType

**dyecolorgroupinfo** (3): dyeColorDataList, iconPath, dyeColorGroupName

**effectinfo** *DLC* (5): targetColorLerpType, hasPreset, effectDataList, hasEquipType, meshEffectDataList

**elementalmaterialinfo** (17): flag, parentMaterialKeyListDeprecatedXXX, elementalMaterialStatDataList, isSystemType, sceneObjectSpawnableType, fuelEndPassiveSkillLevel, fuelEndPassiveSkillKey, fuelEndActiveSkillLevel, fuelEndActiveSkillKey, elementalMaterialStateDataList, useTemperatureTransferMargin, maxStatList, minStatList, elementalMaterialKey, elementalMaterialSystemType, fuelStandardObbSize, totalFuelAmount

**equiptypeinfo** (17): enableTransfer, isCriticalCollidable, useActionOnQuickSlot, enableEnchant, dyeRotationValue, cameraPresetHash, equipTypeName, equipAbleHashList, useResourceItemType, destroyedAiEvent, applyStatusGroupInfoOnActivate, fakeEquipReserveSlotData, isShowStamina, applyPassiveSkillOnActivate, onGuardDamageReductionPercent, decreaseEndurancePercent, showHelmOnBattleStance

**faction** *DLC* (16): factionEventDataList, stealthOptionList, factionColor, isEmptyMisc, contributionWorkerInfo, contributionSubLevelInfo, factionRelationGroupInfo, tradeRewardDropsetInfo, representFactionInfo, factionGroupInfo, factionUiCardList, stageIconPath, categoryType, memo, knowledgeInfo, flagComponentName

**factiongroup** *DLC* (5): uiIconPath, knowledgeInfo, uiDailyQuestImagePath, factionInfoList, factionGroupName

**factionnode** *DLC* (28): observeData, useCustomWayPointforDev, religionBlockCostList, religionMaxBlockDay, religionSubLevelInfo, religionEffectRegionInfoList, factionType, factionScheduleInfoList, workerCount, subInnerTypeString, bitMapColorKey, knockDownCondition, factionEventDataList, researchDataList, nodeLineMainFactionInfoList, childFactionInfoList, nodeRadius, worldPosition, resourceItemList, applySkillDataList, wayPointDataList_deprecated, revivalStageInfoList, skillTreeInfo, knowledgeInfo, storeInfo, connectResearchNodeInfo, memo, royalSupplyInfo

**factionnodespawninfo** *DLC* (3): factionNodeInfo, patrolAISplineDataList, boundaryBox

**factionrelationgroup** (1): relationGroupList

**factionspawndatainfo** *DLC* (4): gimmickSpawnDataList, patrolSpawnData, sequencerSpawnInfo, scheduleSpawnInfo

**factionwaypoint** *DLC* (1): wayPointData

**failmessageinfo** (1): failMessageInfoList

**fieldinfo** *DLC* (21): maxPlayerCount, sequencerSpawnKey, readOnly, addFieldStyle, sceneLevelPath, fieldRegistType, boundaryPositionMin, returnPosition, levelName, spawnPath, crimeRegionBitmapPositionInfo, natureRegionBitmapPositionInfo, alwaysCallVehicle_dev, startSectorIndex, boundaryPositionMax, detectInfo, endSectorIndex, isEnableAutoSave, useFixedFieldTime, regionBitmapPositionInfo, fixedFieldTime

**fieldlevelnametableinfo** (2): levelNameInfoDataList, fieldLevelName

**fieldreviveinfo** *DLC* (7): knowledgeInfo, fieldInfoKey, useDefaultRevive, knowledgeLevel, position, sequencerStageChartDesc, rotationY

**formationinfo** (3): isSuperStrict, absoluteOffset, memberDataList

**gameadvicegroupinfo** *DLC* (5): gameAdviceGroupIconPath, gameAdviceGroupUnknownName, gameAdviceStartIndex, gameAdviceInfoList, gameAdviceGroupName

**gameadviceinfo** *DLC* (12): isUseLoadingView, isDefault, gameAdviceUnknownName, keyMouseInputDescLocalStringInfo, uiVideoPathStringInfo, uiTextureNameStringInfo, isOnce, widgetIdStringInfo, gameAdviceGroupInfo, isShowGuideList, descLocalStringInfo, titleLocalStringInfo

**gameeventhandler** *DLC* (6): eventCondition, playerCondition, gameEventHandlerData, targetCondition, isPendOnBattleState, gameEventType

**gameglobaleffectinfo** (14): projectileKey, condition, projectileChasePhysicsMaterialHash, projectileShotKey, isAdvanced, postProcessData, projectileShotInterval, projectileShotSpread, projectileCreateDelayTime, projectileHeightOffset, projectileShotCount, projectileHitRate, weatherData, effectData

**gameplaytrigger** *DLC* (9): triggerType, safeZoneType, isEnable, uiMapTextureInfo, playerConditionInfo, rotationY, position, targetDataList, worldMapColorR

**gameplayvariableinfo** *DLC* (2): initialVariable, devMemo

**gimmickeventtableinfo** (4): descriptionText, usingTypeFlag, spawnLevelGroupGimmickOnStage, gimmickIndexMatchingType

**gimmickgateconnection** (6): pushKnowledgeToGimmick, materialItemInfo, knowledgeInfo, resultItemInfo, destGateInfo, srcGateInfo

**gimmickgateinfo** (3): rotation, position, fieldInfo

**gimmickgroupinfo** *DLC* (67): spawnDistanceLevel, isMacroGimmick, isPiercedAllyProjectile, isDefaultSpawnDistanceLevel, useParentGimmickPoint, isSpawnComponentInLevel, isSpawnedOnPlatformKeyFrame, isDockingCombinationKeyFrame, isAttackByCollisionDynamic, isAttackByCollisionKeyFrame, isSpreadBreakInCombination, isAttackByCollisionDocking, saveLevelData, remoteCatchPullOutUseAction, gimmickNodeData, isScaleable, isAutoPartialBreak, isTargetable, isKeepAnchor, isAnchorEdgeDisable, useConstraintAchorEdge, isIsolatedAnchorBreakable, isBreakMainPartOnBreak, isSubPart, gimmickAliasDataList, sequencerLevelConnectAliasNameList, attackByCollisionInfoListKey, logoutTimeAfterBreak, isEditorUseable, useSlidingMotionProperty, isUseConstrainSound, isGetKnowledgeWhenGetItem, gimmickConstraintDataList, autoTargetingConstraintDataList, gameEventHandlerList, gimmickInfoList, defaultSpawnReasonHash, unlockableIDataList, sequencerLevelAllowGimmickEventKeyList, initialBodyMotionType, propertyList, linkSignalGroupList, gimmickChartPath, gimmickTagList, gimmickPlacementStyle, gimmickType, gimmickRemoteCatchableData, gimmickInterfaceType, mainGimmickGroupInfoOfCombination, batteryTotalCapacity, batteryInitCapacity, combinationAliasDataList, pushObjectSocketList, stickToObjectType, combinationLinkDataList, targetableRange, interactionUIDistanceLv, elementalStatusInitialStatList, elementalMaterialInfoList, useRemoteCatchFishing, useBuoyancyRestoringCenterOfMass, isLinkDecoGimmick, isHousingGimmick, isBuyable, isWild, stickToObjectSocketList, excludeSequencerBoundary

**gimmickinfo** *DLC* (156): blockNavigation, registerAsPlatformOfSummonee, checkAllyToBreak, initialNavigation, makeNaviVoxelSpecial, checkAllyToBreakUseGimmickInfo, generateEffectData, isBlockRoadSpawnStageObstacle, canDisassemble, gimmickOnTimeGroupDataList, transmutationMaterialItemList, transmutationMaterialGimmickList, timerRandomInterval, transmutationMaterialItemGroupList, motionTypeAsPlatform, movableNavigation, emojiTextureID, gimmickName, gimmickChartParameterList, devMemo, triggerVolumeGroupDataList, gimmickTagList, elementalReceiverColliderGroupDataList, triggerCheckTargetDataList, gimmickGroupInfo, prefabPath, gimmickInteractionOverrideDataList, breakableObjectInfo, useSubPartForInteraction, useInteractionUISocket, gimmickNameHash, propertyList, vehicleInfo, targetableRange, hasObstacleUseType, isUnique, isHousingGimmick, isHandCatchable, isSavePresetTarget, isPuzzleGimmick, maxFertilizerAmount, installOriginGimmickInfo, propertyConditionStringListForDebug, fertilizerIntakeAmount, stickToObjectSocketList, stickToObjectType, interactionUIDistanceLv, pushObjectSocketList, summonGimmickDataList, gimmickNodeData, summonItemDataList, summonCharacterDataList, impulseSurroundingDistance, summonRandomDataList, pageGimmickInfo, inspectDataList, gimmickAttachTargetDataList, transformSetList, eventKeyGuideList, targetSealPartGimmickInfoList, bodyMass, remoteCatchPullInDurationTime, isLevelGimmickQuickRespawn, isTwoHandsRemoteCatch, cogWheelSawToothCount, constraintSpeedLevel, dropRollCount, cogWheelTriggerScale, dropSetInfoList, dropOffsetSocketName, buyableDropItem, dropInfoDataList, pushableDirection, sealCompleteCount, snapDialData, pendulumData, hoveringData, forceFieldTargetType, triggerCheckTargetType, keepClimbPointWhenBroken, attackImpulseCompleteData, boardKey, batteryTotalCapacity, batteryInitCapacity, centerOfMass, collisionBodyData, physicsContactEventDeltaVelocityThreashold, physicsBreakingDeltaVelocityThreashold, growthDataList, controlMaterialParamValueList, convertItemInfo, isInstallable, allyGroupInfo, uiMapTextureInfo, detectCustomRenderIndex, isTargetable, saveLevelData, additionalHeightOnCatched, knowledgeInfo, saveOption, customVolumeGroupDataList, elementalStatusInitialStatList, defaultSpawnReasonHash, defaultSpawnReasonData, isBuyable, isWild, useRemoteCatchFishing, excludeSequencerBoundary, forceCursorAimTargetable, autoSpawnEnviornmentDetailEffect, gimmickFactionInoMode, isAttachTargetOfOtherGimmick, propagateSkillFromParentActor, isShowInteractionByTrigger, elementalMaterialInfoList, respawnTimeSeconds, applyOffsetByScreenSpaceCasting, spawnableVisibleOnly, gamePlayObjectShareData, initScale, shaderMaterialEffectType, craftToolData, jamReactionType, jammedLogoutEffectName, collectFilter_Dev, housingSupportPlaneScale, physicsQualityPreset, knowledgeExtractType, equipDockingSpawnDistanceLevel, spawnDistanceLevel, useOnDemandCombination, collisionGroupLayer, physicsTriggerDataList, elementalAreaWithMaterial, miniGameDataList, trafficBoxDataList, factionStructure, housingItemPlacementTypeFlag, housingGimmickSpecialType, housingStackableTypeFlag, buoyancySubmersionRatio, dialogDataList, characterStepHeight, breakDropOffsetDistance, defaultAliasName, breakTypeFromParent, elementalAreaDataList, weakPointEffectDataList, isCollectOnlyGimmick, isAlwaysSave, useGroupingRemoteCatch, isBlockSpawnOnAwayFromOriginTransform, snowRatio, applyGimmickStateToItem, massLevel, sealData

**globalgameevent** *DLC* (5): eventDesc, uiIconPath, executeDataList, targetRegionInfoList, globalGameEventGroupInfo

**globalgameeventgroup** *DLC* (2): executePercent, globalGameEventInfoList

**globalstagesequencerinfo** *DLC* (11): groupName, sequencerDescList, playerBehaviorPlayCondition, loadingTargetInfo, groupLeaderInfo, useReserve, gameEventExecuteData, playerBehaviorSpaceRadius, ignorePlayerState, playerBehaviorSpaceCheckOffsetY, playerBehaviorFloorCheckDistance

**interactioninfo** *DLC* (34): isPlayerInterruptable, isCatchInteractionForEditor, fixRotationWhileInteraction, useActionGotoOffset, subInteraction, cancelOnMoveFail, waitForInteraction, dialogSetInfo, interactionPopItemList, showMainMenuPanelName, interactionTag, useFacingGotoTransform, showMainMenuEventName, allowInteractionWhileInteraction, showWhenTargeted, checkObjectOnTop, autoMovingStopDistance, showUIAtPivotSocket, enableOnDockingOrCatch, onPreemptionSuccessAiEventKey, sequencerStageChartDesc, rewardDropSetInfo, uiKeyTriggerSoundName, pivotSelectionTarget, interactionName, interactionConditionDataList, interactionPivotList, categoryInfo, autoInteractionType, buttonClickType, inputKeyMapName, interactionType, preemptionType, interactionShowUIType

**inventory** *DLC* (8): pushItemAlertUIText, isMoveableInventory, inventoryMoveDataList, pushableItemTypeList, pushableCheckType, excludedItemTypeList, maxSlotCount, defaultSlotCount

**itemgroupinfo** *DLC* (9): orderIndex, itemInfoList, iconPath, itemCageType, isMonsterOnlyEquip, isShowCategoryString, isAlwaysFoldItemGroup, itemGroupInfoList, groupName

**iteminfo** *DLC* (102): isEditableGrime, isDyeable, quickSlotIndex, isDestoryWhenBroken, itemTier, reserveSlotTargetDataList, applyDropStatType, isImportantItem, transmutationMaterialGimmickList, canDisassemble, transmutationMaterialItemGroupList, transmutationMaterialItemList, multiChangeInfoList, isRegisterTradeMarket, discardable, isEditorUsable, sealableCharacterInfoList, sealableItemInfoList, sealableGimmickTagList, sealableGimmickInfoList, sealableMoneyInfoList, sealableTribeInfoList, gimmickUnlockMessageLocalStringInfo, deleteByGimmickUnlock, itemMemo, extractMultiChangeInfo, gimmickInfo, filterType, maxDropResultSubItemCount, gimmickTagList, isAllGimmickSealable, useDropSetTarget, categoryInfo, equipableLevel, knowledgeObtainType, knowledgeInfo, equipPassiveSkillList, destroyEffecInfo, applyMaxStackCap, useImmediately, moneyIconPath, mapIconPath, itemType, useMapIconAlert, materialMatchInfo, materialKey, itemDesc2, itemDesc, equipTypeInfo, inventoryInfo, itemTagList, occupiedEquipSlotDataList, consumableTypeList, equipAbleHash, itemIconList, itemUseInfoList, maxStackCount, brokenItemPrefixString, itemName, maxEndurance, respawnTimeSeconds, repairDataList, sharedCoolTimeGroupNameHash, isLogoutAtUseItem, moneyTypeDefine, itemBundleDataList, enableEquipInCloneActor, emojiTextureID, isPreorderItem, isBlockedStoreSell, unpackedItemInfo, packedItemInfo, lookDetailGameAdviceInfoWrapper, convertItemInfoByDropNPC, enableAlertSystemToUI, lookDetailMissionInfo, isSaveGameDataAtUseItem, usableAlert, hackableCharacterGroupInfoList, maxChargedUseableCount, discardOffsetY, itemGroupInfoList, isShieldItem, hideFromInventoryOnPopItem, isWild, isTowerShieldItem, dynamicPageDataList, fixedPageDataList, inspectAction, inspectDataList, cooltime, defaultSubItem, sharpnessData, itemChargeType, prefabDataList, dropDefaultData, gimmickVisualPrefabDataList, enchantDataList, dockingChildData, priceList, defaultTexturePath, inventoryChangeData

**itemuseinfo** *DLC* (1): itemUseInfoData

**jobinfo** (4): parentInfo, hasChild, childList, name

**knowledgegroupinfo** *DLC* (12): childKnowledgeGroupInfoList, knowledgeInfoList, isShowUI, parentKnowledgeGroupInfo, isMeditationLearnable, isShowUIAlert, knowledgeGroupUnknownName, knowledgeGroupName, uiTextureName, knowledgeGroupDesc, uiComponentName, knowledgeGroupIconPath

**knowledgeinfo** *DLC* (27): isDefault, uiTextureName, learnApplySkillInfo, sharedLevelMainKnowledgeInfo, meditationResourceList, knowledgeAliasMap, sharedLevelKnowledgeInfoList, bitmapColorR, itemInfo, learningStageInfo, learningPosition, isShowUIAlert, isShowUI, uiComponentName, isLegendaryAnimal, knowledgeGroupList, knowledgeFromList, linkKnowledgeNodeList, knowledgeLevelDataList, factionInfo, expandMercenaryType, skillInfo, factionNodeInfo, gimmickInfoList, characterInfoList, stageInfoList, regionInfoList

**levelactionpointinfo** (2): levelActionPointGroupList, accessType

**levelgimmicksceneobjectinfo** *DLC* (21): levelGimmickSceneObjectDataList, levelName, discoverNearFog, mapIconTextureInfo, discoverGimmickStateHash, isSubInnerGimmick, useGuideEffect, onDiscoverOnlyEnable, checkGameLevelLoadState, oreVeinIndex, guideEffectSocketName, ignoreSameGimmickDiscoverDistance, discoverType, fogDistance, fogMapIconTextureInfo, overAbyssFogMapIconTextureInfo, overAbyssIconTextureInfo, discoverDistance, overAbyssFogDistance, useTeleport, showIconConditionType

**localstringinfo** *DLC* (2): isVisible, gameString

**materialblooddecalinfo** (2): bloodDecalVariationData, skillKey

**materialmatchinfo** *DLC* (5): soundWeaponKeyHash, effectArmorKeyHash, physicsMaterialName, soundArmorKeyHash, effectWeaponKeyHash

**materialrelationinfo** (1): materialRelationMatchUpDataList

**mercenaryinfo** (12): setNewMercenaryIsMain, isControllable, isForceStackable, mainMercenaryPerTribe, useCampLevel, isSellable, spawnPositionType, applyEquipItemStat, defaultLimitHireCount, defaultLimitSummonCount, farFromLeaderOption, maxLimitHireCount

**minigamedatainfo** *DLC* (13): defaultRewardDropSetInfo, entranceFeeList, npcDataList, playerDataList, gameEventHandlerInfo, spawnDataList, gameAdviceInfoList, knowledgeInfo, scriptName, uiViewID, phasePanelTagName, needChangeCharacterScale, useDeactiveResult

**missioninfo** *DLC* (37): showMiniMap, checkCompleteCountAtOnce, ignoreRepeatOnDead, isOperationMission, targetQuestDialogKey, isShowAlertPlaying, checkOverlapType, existStart, optional, existComplete, existHaveCount, preCheck, existFail, missionFunctionList, parentMissionInfo, repeatCondition, challengeEventList, completeTime, limitTime, completeType, completeCount, resultDataList, rewardList, uiDesc, rewardInventoryKey, completeName, name, completeLog, desc, subMissionList, parentQuest, branchMissionList, executeStageList, fieldReviveList, startPlayerList, triggerVolumeData, giveUpFieldReviveList

**multichangeinfo** *DLC* (22): subGroupStringInfo, groupStringInfo, resultDropInfoList, complteDescription, additionalDropInfoList, fixedMaterialDataList, isAllowMaterialItemSelfSame, elementalStatusInfo, recipeItemGroupInfoList, name, elementalMaterialStateList, enchantRecipeDesc, description, conditionList, itemConsumeType, isFromItemInfo, needKnowledgeInfo, isWithSealedItem, isResultItemForWarehouse, isMaterialItemOnlySameItemNo, isApplyEnchantLevel, craftToolInfo

**npcinfo** *DLC* (12): interactionName, shopName, dyeTextureSetDataList, dyeColorGroupDataList, storeInfo, iconPath, npcGreetFriendly, couponItemInfo, shopScenekey, npcFunctionTypeFlag, exchangeButtonText, exchangeGroupKey

**partprefabdyeslotinfo** (2): subMeshList, meshFileName

**partprefabdyetexturepalleteinfo** (2): textureSetArray, textureSetIndex

**patterndescriptioninfo** *DLC* (7): stringFormat, iconName, descriptionParsed, paramList, priorityColorType, uiActiveShowLevel, uiPassiveShowLevel

**platformachievementinfo** *DLC* (7): questkey, type, questGroupPlatformId, questGroupkey, questLinkInfoList, platformAchievementIds, missionInfo

**questgaugeinfo** *DLC* (9): completeEventData, startEventData, targetMissionInfoList, questInfoList, factionInfoList, excludeStageInfoList, percent, factionNodeInfoList, parentQuest

**questgroupinfo** *DLC* (12): isSave, factionGroupInfo, isAutoSave, isDev, name, questType, questList, questGroupDesc, stageIconPath, debugColor, stageImagePath, stageTextIconPath

**questinfo** *DLC* (31): npcDialogMustCondition, dialogMustMissionInfoList, isContinuousMission, isSave, debugColor, playableMissionCount, stageImagePath, testTag, playableStageCount, gameStartSubTimeline, gameStartStage, questDialogFilterDataList, memo, gaugeList, executorQuestList, stageList, missionList, startStage, startMission, stageTextIconPath, stageIconPath, desc, name, factionInfo, questGroupInfo, branchData, factionStateData, branchDataList, startPlayerList, questCategory, questType

**quicktimeeventinfo** (1): quickTimeEventDataList

**regioninfo** *DLC* (20): overriedMaxHeight, bitmapColor, fogClearCondition, regionType, isTown, limitVehicleRun, isUIMapDisable, isWild, displayRegionName, regionEnterknowledgeInfoList, knowledgeInfo, childRegionInfoList, parentRegionInfo, isNonePlayZone, isSaveGimmickRegion, isWorldMapRoadPathFindable, vehicleMercenaryAllowType, domainFactionList, gimmickAliasPointerList, tagList

**relationinfo** (8): detectRestrictCount, order, doCompleteNotPriorityActor, detectMemorizeTime, isDetectEventOnly, detectValueRatio, gimmickTagDataList, relationReactionType

**reserveslot** (14): sendGimmickEventKeyForSlotDataChanged, targetItemGroupList, isSelfPlayerOnly, fillDataList, convertItemInfo, reserveSlotType, memo, enableTribeList, usingType, enableSpecialNameHashList, enableVehicleList, timeLimit, autoUseItemInfo, coolTime

**royalsupply** (3): stageInfo, defaultRandomList, royalSupplyRandomMap

**sequencerspawninfo** *DLC* (5): isRandom, stageType, matchTagHash, sequencerSpawnDataList, description

**skill** *DLC* (31): maxLevel, reserveSlotInfoList, buffSustainFlag, skillGroupKeyList, devSkillDesc, devSkillName, videoPath, useBatteryStat, useDriverResourceStatList, isLearnUseArtifact, isUiUseAllowed, isUseChildPatternDescriptionBuffData, allowSkillWithLowResource, uiType, damageType, needUpgradeExperienceGraph, needUpgradeItemCountGraph, usableCondition, usableCharacterInfoList, factionInfo, learnKnowledgeInfo, useResourceItemList, useResourceStatList, buffLevelList, cooltime, parentSkill, skillGroupKey, applyType, learnLevel, needUpgradeItemInfo, iconPath

**skillgroupinfo** (2): skillKeyList, groupName

**skilltreegroupinfo** (6): skillGroupName, skillTreeInfoList, uiTextureIconPath, skillGroupDesc, factionNodeInfo, characterInfo

**skilltreeinfo** *DLC* (12): uiTextureIconPath, uiGridSizeY, skillNodeList, uiPageName, firstFocusSkillInfo, statNodeList, firstFocusPosition, firstFocusZoom, factionInfo, characterInfo, uiGridSizeX, itemInfo

**socketgroupinfo** (1): list

**socketinfo** (2): socketName, iconPath

**spawningpoolautospawninfo** *DLC* (12): meshNameList, spawnList, type, spawningPoolData, nearOuterRadius, nearInnerRadius, useRandomRotation, spawnSafetyDistance, attachToSocket, checkForbiddenArea, collectFilter_Dev, isExistIndoorType

**specialmode** *DLC* (21): disableOcclusionCulling, exclusiveWithDetect, changeMinimapScale, disablePlayerTargetable, isAllowDialog, isMinimapZoomOut, detectModeAreaData, optionList, modeRadius, playerTimeScale, skillLevel, passiveSkill, cancelInputKeyHash, inputKeyHash, isHighPriority, hasNearByTargetOption, activeConditionInfo, type, timeScale, postProcessSequencerName, playerActionLimitDesc

**stageinfo** *DLC* (79): npcShopCharacterInfo, completeImagePath, closeDialogString, closeDialogSpeakerCharacter, updatePriority, closeDialogSoundEventName, stageKnowledge, completeAlertType, levelNameList, rewardDropSetInfoList, guideEffectName, globalEffectData, stageIconPath, fieldReviveInfo, stageImagePath, stageTextIconPath, randomPercent, randomSpawnCount, completeCount, randomRepeatTime, scheduleCompleteCondition, subTimelineBreakDescList, itemConditionAndRemoveArray, scheduleStageCompleteAIEventList, platformCharacter, forbiddenCharacterList, platformSocketName, platformDockingTagHash, isFactionSequencer, isIgnoreDistance, resetSecond, factionSequencerSpawnTagHash, executorMissionList, childStageList, executeTargetStageList, executorStageList, closeCondition, playCondition, startPlayerList, fieldInfo, closeFilterByGroup, closeFilter, questType, globalFilterCharacterList, parentQuest, stageDataType, ownerMissionInfo, parentStage, stageDesc, name, sequencerDesc, completeLog, spawnFactionNodeInfo, spawnFactionSpawnDataInfo, stageCategory, disableFactionSpawnPartyNameHashList, evadeProjectile, disableGiveUp, isPlayableOnWanted, followParentReaction, ignoreFactionClose, useRevivePointForDead, useMercenaryLogout, showStageIcon, changeTime, saveSchedule, isSave, isForceSpawnAfterRetreat, hasDynamicActor, isForceSpawnAllActor, isForceSpawnNearDistance, spawnBlockTypeFlag, stageGameEventDataList, weatherStartBlendTime, weatherInfo, weatherIngTime, weatherEndBlendTime, endTime, beginTime

**statusgroupinfo** *DLC* (5): regenStatusIndexList, statusInfoList, regenerateStatusInfoList, statusIndexList, elementalStatusInfoList

**statusinfo** *DLC* (31): isResetOnRevive, statLevelData, uiTemplateName, notEnoughResourceMessage, uiComponentName, useLimitHitMaxStat, useLimitHitMinStat, minHashCode32, statusKeyHashCode32, isFullRecoverWhenRevived, maxHashCode32, isRepeatUpdateFromServer, usePercent, actualStatusKeyToRefer, buffInfo, staticStatType, statType, activeKnowledgeInfo, elementalStatType, reserveSlotInfoList, sendGimmickEventKeyForStatChanged, useInitValueZero, isHardCoded, maxResistanceStatusInfo, minResistanceStatusInfo, isElementalStat, isResistanceStat, decreaseOnItemBroken, blockRegenOnMinStatTick, statusIndexXXXXX, regenerateType

**storeinfo** *DLC* (18): customMeshOBBMaxLength, notSaleItemTypeList, useHousingGimmick, fixedPrice, reducePriceByLootedDeadBody, resetHour, sellableCharacterConditionLogic, buyableStockCount, resetDay, sellableType, sellableStockCount, saleItemTypeList, stockDataList, exchangeItemInfoForBuy, sellPercents, exchangeItemInfoListForSell, priceIncreasePercentList, storeType

**stringinfo** *DLC* (1): buffer

**sublevelinfo** *DLC* (20): subLevelExpDataList, rewardDropSetInfo, varyExperienceList, additionalRewardList, additionalBuffApplyMercenaryInfo, varyExpPerDonationDataList, globalStageSequencerInfo, factionInfoForContribution, exp, maxLevel, alertComponentName, conditionInfo, knowledgeInfo, alertComponentNameForVaryExp, moneyInfo, buffInfo, minLevel, expIconPath, buffAddPercentType, isRelativeWithCamp

**terrainregionautospawninfo** *DLC* (21): isOnlyCheckData, isOnlySummonData, tagList, stageCategory, allTerrainRegion, isDefaultActivated, bitmapColorListForSpawn, bitmapPositionInfo, regionInfoList, autoSpawnSplineExceptName, spawnRegionTagList, notSpawnRegionInfoList, spawnList, notSpawnRegionTagList, roadGroupType, voxelType, autoSpawnSplineName, possibleList, fishSummonTimeFrquencyType, spawnAtHeightFieldLandScape, spawnReasonList

**terrainregionnaviinfo** (1): isForestRegion

**tribeinfo** (26): footStepTypeEffectName, parentTribeInfo, bumpTypeHash, tribeMassLevel, wantedCrimeType, footMaterialKey, characterPauseType, interactionUIDistanceLv, tamedSkillList, ignoredReactionInSafeZoneFlag, detourMaxDegree, ignoreWaterFall, velocityDampSpeed, activityWaterDepth, weaponMaterialKey, tribeNameForEditor, armorMaterialKey, baseMaterialKey, isBird, isHumanoid, hasChild, isDeathByDrowning, detourOnRoad, detectModeShowEnemy, escapePlatform, ignoreOverlapPush

**triggerregioninfo** (1): presetList

**uimaptextureinfo** *DLC* (42): useChangeScaleWhenZoomOut, useChangeScale, minimapForceUpdateIcon, useAutoAbyssLayer, isKeepShowByCharacterInfo, indoorStateForceShow, isDiscoverGimmickIcon, isUIMapNPCType, isUIMapDebugQuestAreaType, isActorType, isUIMapMissionType, isAlwayShowMinimap, isPerspectiveIcon, isFixScaleIconImage, checkHasOwnerActorIcon, lerpSize, lerpMaxZoom, filterType, changeScaleRatio, isRegionKnowledgeIcon, isShowTooltip, isUIMapDebugQuestType, isUIMapQuestType, isSimpleMaterial, isFlexibleIcon, autoRemoveDistance, tooltipText, minScale, maxScale, lerpMinZoom, lerpIconMinSize, uiMapLayerType, uiSmallTextureName, knowledgeInfo, mapIconType, filterGroupName, gameplayTriggerInfo, isFlexibleSize, zIndex, worldPosition, uiTextureName, uiTemplateName

**uisocialaction** (4): quickSlotUiIndex, quickSlotUiTabIndex, description, name

**validscheduleaction** (3): type, actionNameHashList, keywordLowerStringList

**vehicleinfo** *DLC* (18): sendDamageTo, uiMapTextureInfo, maxAllowableHeight, characterSwitchable, riderSpawnLowerAction, riderSpawnUpperAction, escapeRoadGroupType, vehicleSpawnUpperAction, callVehicleVoxelType, cargoSeatIndexList, showCountOnUI, isMainDischargeable, iconPath, vehicleTypeNameHash, vehicleSeatDataList, maxVehicleSeat, parentLinkAttachDataList, maxParentLinkAttachCount

**vibratepatterninfo** (3): easeType, vibratePatternDataList, reverseEase

**wantedinfo** (2): useTargetPrice, increasePrice

## Tables without a schema

activitypresetinfo, aimemoryinfo, bankinfo, contentsphaseinfo, entitlementinfo, equipslotinfo, factionmanagement, factionoperationgroupinfo, factionreblockadinginfo, gamestartinfo, gameversiondatainfo, houseinfo, housingobjectgroupinfo, housingobjectinfo, keymap, levelinfo, managementbuffinfo, managementneedssynergyinfo, mercenarygroupinfo, npcactivitygroupinfo, npcactivityinfo, npcfriendlyinfo, npcnameinfo, personalityinfo, quickslotinfo, statchangeinfo, uifiltergroupinfo, uitalktreeinfo
