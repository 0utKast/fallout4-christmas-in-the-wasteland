Scriptname NEY_MainQuestScript extends Quest

; --- Referencias y marcadores clave ---
ObjectReference Property RadioClaraBeacon Auto Const
ObjectReference Property RadioSantaBeacon Auto Const
ObjectReference Property ClaraRadioRef Auto Const
ObjectReference Property ClaraTreeRef Auto Const
ObjectReference Property TomasPumpRef Auto Const
ObjectReference Property TomasCoolerRef Auto Const
ObjectReference Property F0LitEnableMarker Auto Const
ObjectReference Property F1CampEnableMarker Auto Const
ObjectReference Property F2C3TruceEnableMarker Auto Const
ObjectReference Property F3DCFinaleEnableMarker Auto Const
ObjectReference Property DmndChristmasEnableMarker Auto Const
ObjectReference Property FarolNavidadDCRef Auto Const
ObjectReference Property CartaCalebRef Auto Const
ObjectReference Property DespedidaArbolRef Auto Const
ObjectReference Property SantaClearMarker Auto Const
ObjectReference Property SantaTruceMarker Auto Const
ObjectReference Property SantaDCMarker Auto Const
ObjectReference Property ClaraCampMarker Auto Const
ObjectReference Property ClaraDCMarker Auto Const
ObjectReference Property TomasDCMarker Auto Const
ObjectReference Property MateoDCMarker Auto Const
ObjectReference Property ZonaSenalMapMarker Auto Const
ObjectReference Property ZonaSenalTargetRef Auto Const
ObjectReference Property ClaroInviernoMapMarker Auto Const
ObjectReference Property ValvulaRef Auto Const
ObjectReference Property BombillaRef Auto Const
ObjectReference Property MecanismoMateoRef Auto Const

; --- Actores ---
Actor Property ClaraRef Auto Const
Actor Property SantaRef Auto Const
Actor Property TomasRef Auto Const
Actor Property MateoRef Auto Const
Actor Property CalebRef Auto Const
Actor Property MartaRef Auto Const

; --- Facciones de tregua ---
Faction Property TruceRaiderFaction Auto Const
Faction Property TruceCaravanFaction Auto Const

; --- Indumentaria de Santa ---
Armor Property SantaSuitArmor Auto Const
Armor Property SantaHatArmor Auto Const

; --- Variables Globales Epistemicas EDG ---
GlobalVariable Property GlobClaraRadioRepaired Auto Const
GlobalVariable Property GlobClaraTreeLit Auto Const
GlobalVariable Property GlobClaraReplyHeard Auto Const
GlobalVariable Property GlobChispa1State Auto Const
GlobalVariable Property GlobChispa2State Auto Const
GlobalVariable Property GlobChispasDone Auto Const
GlobalVariable Property GlobCalebHeard Auto Const
GlobalVariable Property GlobMartaHeard Auto Const
GlobalVariable Property GlobProvisionsGiven Auto Const
GlobalVariable Property GlobDCChristmasActive Auto Const

; --- Objetos de mision ---
MiscObject Property ValvulaItem Auto Const
MiscObject Property BombillaItem Auto Const
MiscObject Property RegaloTomasItem Auto Const
MiscObject Property MecanismoCuerdaItem Auto Const
MiscObject Property CajaMusicaClaraItem Auto Const
MiscObject Property ProvisionesSantaItem Auto Const
MiscObject Property FarolEsperanzaItem Auto Const
Book Property AnotacionesSantaNote Auto Const
Book Property DespedidaSantaNote Auto Const
Potion Property CampanaTreguaItem Auto Const

; --- Mensajes y locaciones ---
Message Property MsgSigClaraTooFar Auto Const
Message Property MsgSigClaraFar Auto Const
Message Property MsgSigClaraNear Auto Const
Message Property MsgSigSantaFar Auto Const
Message Property MsgSigSantaNear Auto Const
Message Property MsgRadioClaraFound Auto Const
Message Property MsgClaraAreaMarked Auto Const
Message Property MsgRadioSantaFound Auto Const
Message Property MsgDCLightsOn Auto Const
Message Property MsgDCLightsOff Auto Const
Message Property MsgRewardUnlocked Auto Const
Location Property DiamondCityLoc Auto Const
Worldspace Property CommonwealthWorld Auto Const
Quest Property RadioClaraQuest Auto Const
Quest Property RadioSantaQuest Auto Const
Scene Property RadioClaraScene Auto Const
Scene Property RadioSantaScene Auto Const
Sound Property SoundMilagroDC Auto Const
Sound Property SoundRadioClaraVoice Auto Const
Sound Property SoundCajaMusica Auto Const
Sound Property SoundDCNochePaz Auto Const
Sound Property SoundPingLow Auto Const
Sound Property SoundPingMid Auto Const
Sound Property SoundPingHigh Auto Const

; --- Estado interno persistente ---
Bool Property bRadioRepaired = False Auto
Bool Property bTreeLit = False Auto
Bool Property bRadioEmitted = False Auto
Bool Property bChispa1Done = False Auto
Bool Property bChispa2Done = False Auto
Bool Property bTreguaPura = True Auto
Bool Property bDiamondCityChristmasActive = False Auto
Bool Property bSantaDeparted = False Auto
Bool Property bIntroNotified = False Auto
Bool Property bClaraVoicePlayed = False Auto
Bool Property bAreaMarked = False Auto
Bool Property bZoneReached = False Auto
Bool Property bTooFarNotified = False Auto
Float Property fLastBellTime = -100.0 Auto

Int iChispa1State = 0
Int iChispa2State = 0
Bool bSantaMovedToTruce = False
Bool bPlayerLeftDCAfterReward = False
Int iClaraVoiceInst = -1
Float fClaraVoiceElapsed = 0.0
Float fClaraVoiceStartTime = 0.0
Int iDCNochePazInst = -1
Bool bDCNochePazPlayedThisVisit = False

Int iTimerClaraSig = 1
Int iTimerSantaSig = 2
Int iTimerDCBridge = 3
Int iTimerF0Response = 4
Int iTimerProxCheck = 5
Int iTimerIntroNotify = 6
Int iTimerSignalBeep = 7
Int iTimerClaraTuneWait = 8
Int iTimerClaraVoiceTick = 9
Int iTimerSceneGuard = 10

Event OnInit()
    EnsureQuestBootstrapped()
    EnsureSantaNoGlasses()
EndEvent

Event OnQuestInit()
    EnsureQuestBootstrapped()
    EnsureSantaNoGlasses()
EndEvent

Function EnsureSantaNoGlasses()
    If SantaRef != None
        Outfit santaOtft = Game.GetFormFromFile(0x00000811, "NavidadEnElYermo.esp") as Outfit
        If santaOtft != None
            SantaRef.SetOutfit(santaOtft)
        EndIf
        Form glasses = Game.GetFormFromFile(0x001C4BE8, "Fallout4.esm")
        If glasses != None && SantaRef.GetItemCount(glasses) > 0
            SantaRef.UnequipItem(glasses, False, True)
            SantaRef.RemoveItem(glasses, 99, True)
        EndIf
    EndIf
EndFunction

Function RefreshSantaOutfit()
    If SantaRef == None
        Return
    EndIf
    Armor suit = SantaSuitArmor
    If suit == None
        suit = Game.GetFormFromFile(0x0000081A, "NavidadEnElYermo.esp") as Armor
    EndIf
    Armor hat = SantaHatArmor
    If hat == None
        hat = Game.GetFormFromFile(0x0000081C, "NavidadEnElYermo.esp") as Armor
    EndIf
    If suit != None
        If SantaRef.GetItemCount(suit) == 0
            SantaRef.AddItem(suit, 1, True)
        EndIf
        If !SantaRef.IsEquipped(suit)
            SantaRef.EquipItem(suit, True, True)
        EndIf
    EndIf
    If hat != None
        If SantaRef.GetItemCount(hat) == 0
            SantaRef.AddItem(hat, 1, True)
        EndIf
        If !SantaRef.IsEquipped(hat)
            SantaRef.EquipItem(hat, True, True)
        EndIf
    EndIf
EndFunction

Function SetEpistemicGlobal(GlobalVariable akProp, Int aiLowFormId, Float afVal)
    GlobalVariable g = akProp
    If g == None
        g = Game.GetFormFromFile(aiLowFormId, "NavidadEnElYermo.esp") as GlobalVariable
    EndIf
    If g != None && g.GetValue() != afVal
        g.SetValue(afVal)
    EndIf
EndFunction

Function SyncEpistemicGlobals()
    Float rRep = 0.0
    If bRadioRepaired
        rRep = 1.0
    EndIf
    Float tLit = 0.0
    If bTreeLit
        tLit = 1.0
    EndIf
    Float replyH = 0.0
    If GetStageDone(50) || GetStage() >= 50
        replyH = 1.0
    EndIf
    Float cDone = 0.0
    If bChispa1Done
        cDone += 1.0
    EndIf
    If bChispa2Done
        cDone += 1.0
    EndIf
    Float calH = 0.0
    If GetStageDone(202)
        calH = 1.0
    EndIf
    Float marH = 0.0
    If GetStageDone(204)
        marH = 1.0
    EndIf
    Float provG = 0.0
    If GetStageDone(206)
        provG = 1.0
    EndIf
    Float dcXmas = 0.0
    If bDiamondCityChristmasActive
        dcXmas = 1.0
    EndIf
    SetEpistemicGlobal(GlobClaraRadioRepaired, 0x00000890, rRep)
    SetEpistemicGlobal(GlobClaraTreeLit, 0x00000891, tLit)
    SetEpistemicGlobal(GlobClaraReplyHeard, 0x00000892, replyH)
    SetEpistemicGlobal(GlobChispa1State, 0x00000893, iChispa1State as Float)
    SetEpistemicGlobal(GlobChispa2State, 0x00000894, iChispa2State as Float)
    SetEpistemicGlobal(GlobChispasDone, 0x00000895, cDone)
    SetEpistemicGlobal(GlobCalebHeard, 0x00000896, calH)
    SetEpistemicGlobal(GlobMartaHeard, 0x00000897, marH)
    SetEpistemicGlobal(GlobProvisionsGiven, 0x00000898, provG)
    SetEpistemicGlobal(GlobDCChristmasActive, 0x00000899, dcXmas)
EndFunction

Function EnsureDCChristmasHelloRunning()
    Quest qHello = Game.GetFormFromFile(0x00001800, "NavidadEnElYermo.esp") as Quest
    If qHello != None && !qHello.IsRunning()
        qHello.Start()
    EndIf
EndFunction

Function StopSceneByLowId(Int aiLowFormId)
    Scene sc = Game.GetFormFromFile(aiLowFormId, "NavidadEnElYermo.esp") as Scene
    If sc != None && sc.IsPlaying()
        sc.Stop()
    EndIf
EndFunction

Function StopObsoleteScenesForStage(Int aiStage)
    If aiStage >= 10
        StopSceneByLowId(0x00000884) ; NEY_Scen_Clara_Intro
    EndIf
    If aiStage >= 30
        StopSceneByLowId(0x00000862) ; NEY_Scen_Clara_Prep
    EndIf
    If aiStage >= 50
        StopSceneByLowId(0x00000883) ; NEY_Scen_Clara_Respuesta
    EndIf
    If aiStage >= 80
        StopSceneByLowId(0x00000863) ; NEY_Scen_Santa_Intro
    EndIf
    If aiStage >= 180
        StopSceneByLowId(0x00000885) ; NEY_Scen_Santa_Chispas
    EndIf
    If aiStage >= 210
        StopSceneByLowId(0x00000866) ; NEY_Scen_Caleb_Tregua
        StopSceneByLowId(0x00000867) ; NEY_Scen_Marta_Tregua
    EndIf
    If aiStage >= 220
        StopSceneByLowId(0x0000088A) ; NEY_Scen_Santa_Tregua
    EndIf
    If aiStage >= 235
        StopSceneByLowId(0x0000088B) ; NEY_Scen_Clara_AvisoDC
    EndIf
    If aiStage >= 260
        StopSceneByLowId(0x0000088C) ; NEY_Scen_Clara_FinDC
        StopSceneByLowId(0x0000088D) ; NEY_Scen_Santa_FinDC
    EndIf
EndFunction

Event Actor.OnPlayerLoadGame(Actor akSender)
    Int stLoad = GetStage()
    StopObsoleteScenesForStage(stLoad)
    If stLoad == 220
        SetStage(230)
    ElseIf stLoad == 235
        StageDiamondCityCastForArrival()
    EndIf
    EnsureQuestBootstrapped()
    stLoad = GetStage()
    If stLoad == 30 && !GetStageDone(40)
        StartTimer(5.0, iTimerF0Response)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf stLoad == 40 && !GetStageDone(50)
        SetObjectiveDisplayed(60, False)
        SetObjectiveDisplayed(50, True)
    ElseIf stLoad == 50 && !GetStageDone(60)
        SetObjectiveCompleted(50, True)
        SetObjectiveDisplayed(50, False)
        SetObjectiveDisplayed(60, True)
    ElseIf stLoad == 240 && !GetStageDone(250)
        SetObjectiveDisplayed(250, True, True)
    ElseIf stLoad >= 260
        Actor akPlayer260 = Game.GetPlayer()
        Form farolK = FarolEsperanzaItem
        If farolK == None
            farolK = Game.GetFormFromFile(0x00000836, "NavidadEnElYermo.esp")
        EndIf
        If akPlayer260 != None && farolK != None && akPlayer260.GetItemCount(farolK) == 0
            akPlayer260.AddItem(farolK, 1, False)
        EndIf
    EndIf
    MigrateExteriorPhase0Position()
    MigrateClaraRefugeLayoutIfNeeded()
    MigratePhase0ItemsIfNeeded()
    MigratePhase1ClearingLayoutIfNeeded()
    MigratePhase2TomasLayoutIfNeeded()
    MigratePhase2MateoLayoutIfNeeded()
    MigratePhase2TruceLayoutIfNeeded()
    SyncTomasCoolerDeliveryIfNeeded()
    SyncMateoProgressIfNeeded()
    ForceAllMainAliases()
    EnsureClaraInsideRefuge()
    RefreshSantaOutfit()
    EnsureSantaNoGlasses()
    SyncEpistemicGlobals()
    If bDiamondCityChristmasActive
        EnsureDCChristmasHelloRunning()
        Actor akPlayer = Game.GetPlayer()
        If IsPlayerInsideDiamondCity(akPlayer)
            StartTimer(0.5, iTimerDCBridge)
        EndIf
    EndIf
EndEvent

Bool Function IsPlayerInsideDiamondCity(Actor akPlayer)
    If akPlayer == None
        Return False
    EndIf
    Worldspace dcW = Game.GetFormFromFile(0x00000F94, "Fallout4.esm") as Worldspace
    If dcW != None
        Return akPlayer.GetWorldSpace() == dcW
    EndIf
    If DiamondCityLoc != None
        Return akPlayer.IsInLocation(DiamondCityLoc)
    EndIf
    Return False
EndFunction

Function StopDiamondCityNocheDePaz()
    If iDCNochePazInst > 0
        Sound.StopInstance(iDCNochePazInst)
        iDCNochePazInst = -1
    EndIf
EndFunction

Function PlayDiamondCityNocheDePaz(Bool abForce = False)
    If !abForce && bDCNochePazPlayedThisVisit
        Return
    EndIf
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf
    StopDiamondCityNocheDePaz()
    Sound snd = SoundDCNochePaz
    If snd == None
        snd = Game.GetFormFromFile(0x00000888, "NavidadEnElYermo.esp") as Sound
    EndIf
    If snd != None
        iDCNochePazInst = snd.Play(akPlayer)
        bDCNochePazPlayedThisVisit = True
    EndIf
EndFunction

Function StageDiamondCityCastForArrival()
    If SantaRef != None && SantaDCMarker != None && SantaRef.GetWorldSpace() != SantaDCMarker.GetWorldSpace()
        SantaRef.MoveTo(SantaDCMarker)
        SantaRef.EvaluatePackage()
    EndIf
    If TomasRef != None && TomasDCMarker != None && TomasRef.GetWorldSpace() != TomasDCMarker.GetWorldSpace()
        TomasRef.MoveTo(TomasDCMarker)
        TomasRef.EvaluatePackage()
    EndIf
    If MateoRef != None && MateoDCMarker != None && MateoRef.GetWorldSpace() != MateoDCMarker.GetWorldSpace()
        MateoRef.MoveTo(MateoDCMarker)
        MateoRef.EvaluatePackage()
    EndIf
EndFunction

Function MigrateClaraRefugeLayoutIfNeeded()
    If ClaraCampMarker == None
        Return
    EndIf
    Cell refugeCell = ClaraCampMarker.GetParentCell()
    If refugeCell != None
        refugeCell.SetPublic(True)
    EndIf
    If ClaraCampMarker.GetPositionX() < 500.0
        ClaraCampMarker.SetPosition(1445.0, -185.0, 72.0)
    EndIf
    If GetStage() < 235 && ClaraRef != None && ClaraRef.GetParentCell() == refugeCell && ClaraRef.GetPositionX() < 500.0
        ClaraRef.SetPosition(1445.0, -185.0, 72.0)
        ClaraRef.EvaluatePackage()
    EndIf
    If ClaraRadioRef != None && ClaraRadioRef.GetPositionX() < 500.0
        ClaraRadioRef.SetPosition(1165.0, -255.0, 128.5)
    EndIf
    If ClaraTreeRef != None && ClaraTreeRef.GetPositionX() < 500.0
        ClaraTreeRef.SetPosition(1515.0, -105.0, 72.0)
    EndIf
    Actor akPlayer = Game.GetPlayer()
    If akPlayer != None && akPlayer.GetParentCell() == refugeCell && akPlayer.GetPositionX() < 500.0
        akPlayer.SetPosition(1207.9, -154.4, 74.0)
    EndIf
EndFunction

Function MigratePhase0ItemsIfNeeded()
    If GetStage() >= 30 || ClaraCampMarker == None
        Return
    EndIf
    Cell refugeCell = ClaraCampMarker.GetParentCell()
    If refugeCell == None
        Return
    EndIf
    ObjectReference vRef = ValvulaRef
    If vRef == None
        vRef = Game.GetFormFromFile(0x00000B24, "NavidadEnElYermo.esp") as ObjectReference
    EndIf
    If !bRadioRepaired && vRef != None && vRef.GetContainer() == None
        Float vx = vRef.GetPositionX()
        Float vy = vRef.GetPositionY()
        Float vz = vRef.GetPositionZ()
        If vRef.GetParentCell() != refugeCell || vx < 1480.0 || vx > 1504.0 || vy < -382.0 || vy > -358.0 || vz < 130.0 || vz > 138.0
            If vRef.GetParentCell() != refugeCell
                vRef.MoveTo(ClaraCampMarker)
            EndIf
            vRef.SetMotionType(vRef.Motion_Keyframed, False)
            vRef.SetPosition(1492.0, -370.0, 131.5)
            vRef.SetAngle(0.0, 0.0, 0.3)
            vRef.EnableNoWait()
        Else
            vRef.SetMotionType(vRef.Motion_Keyframed, False)
        EndIf
    EndIf
    ObjectReference bRef = BombillaRef
    If bRef == None
        bRef = Game.GetFormFromFile(0x00000B25, "NavidadEnElYermo.esp") as ObjectReference
    EndIf
    If !bTreeLit && bRef != None && bRef.GetContainer() == None
        Float bx = bRef.GetPositionX()
        Float by = bRef.GetPositionY()
        Float bz = bRef.GetPositionZ()
        If bRef.GetParentCell() != refugeCell || bx < 1504.0 || bx > 1528.0 || by < -382.0 || by > -358.0 || bz < 130.0 || bz > 138.0
            If bRef.GetParentCell() != refugeCell
                bRef.MoveTo(ClaraCampMarker)
            EndIf
            bRef.SetMotionType(bRef.Motion_Keyframed, False)
            bRef.SetPosition(1516.0, -370.0, 131.5)
            bRef.SetAngle(0.0, 0.0, 0.0)
            bRef.EnableNoWait()
        Else
            bRef.SetMotionType(bRef.Motion_Keyframed, False)
        EndIf
    EndIf
    ObjectReference spareLamp = Game.GetFormFromFile(0x00000B2E, "NavidadEnElYermo.esp") as ObjectReference
    If spareLamp != None && spareLamp.GetParentCell() == refugeCell && (spareLamp.GetPositionX() < 1460.0 || spareLamp.GetPositionY() > -360.0)
        spareLamp.SetPosition(1505.0, -388.0, 123.8)
    EndIf
    ObjectReference radioLamp = Game.GetFormFromFile(0x00000B2B, "NavidadEnElYermo.esp") as ObjectReference
    If radioLamp != None && radioLamp.GetParentCell() == refugeCell && radioLamp.GetPositionZ() < 138.0
        radioLamp.SetPosition(1165.0, -225.0, 142.0)
    EndIf
EndFunction

Function MoveRefToCoord(Int aiFormLow, Float afX, Float afY, Float afZ, Float afRotZDeg)
    ObjectReference r = Game.GetFormFromFile(aiFormLow, "NavidadEnElYermo.esp") as ObjectReference
    If r != None
        Bool wasDisabled = r.IsDisabled()
        If !wasDisabled
            r.DisableNoWait()
        EndIf
        r.SetAngle(0.0, 0.0, afRotZDeg)
        r.SetPosition(afX, afY, afZ)
        If !wasDisabled
            r.EnableNoWait()
        EndIf
    EndIf
EndFunction

Function SetRefEnabledState(Int aiFormLow, Bool abEnabled)
    ObjectReference r = Game.GetFormFromFile(aiFormLow, "NavidadEnElYermo.esp") as ObjectReference
    If r != None
        If abEnabled
            If r.IsDisabled()
                r.EnableNoWait()
            EndIf
        Else
            If !r.IsDisabled()
                r.DisableNoWait()
            EndIf
        EndIf
    EndIf
EndFunction

Function MigratePhase2TomasLayoutIfNeeded()
    ; Deshabilitar siempre las referencias legadas (0x0B50 nevera, 0x0B51 bomba, 0x0B52 nota) cuyas cotas viejas quedaron en el .fos
    SetRefEnabledState(0x00000B50, False)
    SetRefEnabledState(0x00000B51, False)
    SetRefEnabledState(0x00000B52, False)
    SetRefEnabledState(0x00000B90, True)
    SetRefEnabledState(0x00000B91, True)
    SetRefEnabledState(0x00000B92, True)

    ObjectReference stall = Game.GetFormFromFile(0x00000B55, "NavidadEnElYermo.esp") as ObjectReference
    If stall != None && stall.GetPositionX() > -46500.0
        MoveRefToCoord(0x00000B55, -46810.0, -9970.0, 2073.49, 270.0)
        MoveRefToCoord(0x00000B5B, -46785.0, -9982.0, 2150.50, 0.0)
        MoveRefToCoord(0x00000B5C, -46750.0, -9970.0, 2195.00, 0.0)
        MoveRefToCoord(0x00000B6E, -46640.0, -10095.0, 2055.34, 90.0)
        MoveRefToCoord(0x00000B90, -46640.0, -10095.0, 2093.84, 90.0)
        MoveRefToCoord(0x00000B92, -46640.0, -10075.0, 2094.20, 90.0)
        MoveRefToCoord(0x00000B6F, -46635.0, -10185.0, 2057.53, 90.0)
        MoveRefToCoord(0x00000B5F, -46635.0, -9825.0, 2056.65, 90.0)
        MoveRefToCoord(0x00000B91, -46790.0, -9795.0, 2075.23, 90.0)
        MoveRefToCoord(0x00000B57, -46880.0, -9755.0, 2090.00, 35.0)
        MoveRefToCoord(0x00000B58, -46880.0, -9845.0, 2090.00, 105.0)
        MoveRefToCoord(0x00000B59, -46820.0, -10085.0, 2069.82, 15.0)
        MoveRefToCoord(0x00000B53, -46860.0, -10255.0, 2074.53, 0.0)
        MoveRefToCoord(0x00000B5D, -46860.0, -10255.0, 2080.53, 0.0)
        MoveRefToCoord(0x00000B5E, -46860.0, -10255.0, 2098.53, 0.0)
        MoveRefToCoord(0x00000B5A, -46735.0, -10285.0, 2072.72, 284.0)
        MoveRefToCoord(0x00000B56, -47070.0, -9945.0, 2096.31, 90.0)
        MoveRefToCoord(0x00000B54, -47060.0, -9945.0, 2095.69, 90.0)
        If GetStage() < 235 && TomasRef != None
            TomasRef.SetPosition(-46715.0, -9970.0, 2055.72)
            TomasRef.SetAngle(0.0, 0.0, 90.0)
            TomasRef.EvaluatePackage()
        EndIf
    EndIf
EndFunction

Function MigratePhase2MateoLayoutIfNeeded()
    ; Deshabilitar referencias legadas del antiguo taller flotante (0x0B60..0x0B65)
    SetRefEnabledState(0x00000B60, False)
    SetRefEnabledState(0x00000B61, False)
    SetRefEnabledState(0x00000B62, False)
    SetRefEnabledState(0x00000B63, False)
    SetRefEnabledState(0x00000B64, False)
    SetRefEnabledState(0x00000B65, False)
    ; Deshabilitar la antigua caja/mecanismo parpadeante junto a Mateo (0x0B93, 0x0B9A, 0x0B9B, 0x0B9D)
    SetRefEnabledState(0x00000B93, False)
    SetRefEnabledState(0x00000B9A, False)
    SetRefEnabledState(0x00000B9B, False)
    SetRefEnabledState(0x00000B9D, False)

    ; Habilitar campamento de chatarrero abandonado al noreste del taller
    SetRefEnabledState(0x00000BB2, True)
    SetRefEnabledState(0x00000BB4, True)
    SetRefEnabledState(0x00000BB5, True)
    SetRefEnabledState(0x00000BB6, True)
    SetRefEnabledState(0x00000BB7, True)
    SetRefEnabledState(0x00000BB8, True)
    Actor akPlayer = Game.GetPlayer()
    If bChispa2Done || iChispa2State >= 2 || (akPlayer != None && MecanismoCuerdaItem != None && akPlayer.GetItemCount(MecanismoCuerdaItem) > 0)
        SetRefEnabledState(0x00000BB3, False)
    Else
        SetRefEnabledState(0x00000BB3, True)
    EndIf

    If GetStage() < 235 && MateoRef != None && MateoRef.GetPositionX() < -50900.0
        MateoRef.SetPosition(-50445.0, -15750.0, 2504.25)
        MateoRef.SetAngle(0.0, 0.0, 90.0)
        MateoRef.EvaluatePackage()
    EndIf
EndFunction

Function MigratePhase2TruceLayoutIfNeeded()
    ; Deshabilitar siempre el antiguo campamento apretado en las vías (0x0B70..0x0B76)
    SetRefEnabledState(0x00000B70, False)
    SetRefEnabledState(0x00000B71, False)
    SetRefEnabledState(0x00000B72, False)
    SetRefEnabledState(0x00000B73, False)
    SetRefEnabledState(0x00000B74, False)
    SetRefEnabledState(0x00000B75, False)
    SetRefEnabledState(0x00000B76, False)

    If F2C3TruceEnableMarker != None && F2C3TruceEnableMarker.GetPositionX() > -34000.0
        F2C3TruceEnableMarker.SetPosition(-34700.0, -39500.0, 2532.75)
    EndIf
    If SantaTruceMarker != None && SantaTruceMarker.GetPositionX() > -34000.0
        SantaTruceMarker.SetPosition(-34700.0, -39590.0, 2533.62)
        SantaTruceMarker.SetAngle(0.0, 0.0, 0.0)
    EndIf
    Int st = GetStage()
    If st < 235
        ObjectReference calBed = Game.GetFormFromFile(0x00000BCA, "NavidadEnElYermo.esp") as ObjectReference
        If calBed != None && calBed.GetPositionX() < -35230.0
            MoveRefToCoord(0x00000BCA, -35205.0, -39405.0, 2517.41, 90.0)
        EndIf
        Actor chicoFiebre = Game.GetFormFromFile(0x00000BC6, "NavidadEnElYermo.esp") as Actor
        If chicoFiebre != None && chicoFiebre.GetPositionX() < -35230.0
            chicoFiebre.SetPosition(-35205.0, -39465.0, 2522.35)
            chicoFiebre.SetAngle(0.0, 0.0, 90.0)
            chicoFiebre.EvaluatePackage()
        EndIf
        If CalebRef != None && CalebRef.GetPositionX() > -34500.0
            CalebRef.SetPosition(-35025.0, -39490.0, 2534.97)
            CalebRef.SetAngle(0.0, 0.0, 90.0)
            CalebRef.EvaluatePackage()
        EndIf
        If MartaRef != None && MartaRef.GetPositionX() > -33800.0
            MartaRef.SetPosition(-34375.0, -39490.0, 2516.44)
            MartaRef.SetAngle(0.0, 0.0, 270.0)
            MartaRef.EvaluatePackage()
        EndIf
        If st >= 190 && st < 220 && SantaRef != None && SantaRef.GetPositionX() > -34000.0
            SantaRef.SetPosition(-34700.0, -39590.0, 2533.62)
            SantaRef.SetAngle(0.0, 0.0, 0.0)
            SantaRef.EvaluatePackage()
        EndIf
    EndIf
    RefreshTruceNPCOutfit(0x00000BC6, 0x000008A0)
    RefreshTruceNPCOutfit(0x00000BC7, 0x000008A1)
    RefreshTruceNPCOutfit(0x00000BC8, 0x000008A2)
    RefreshTruceNPCOutfit(0x00000BD2, 0x000008A3)
    RefreshTruceNPCOutfit(0x00000BD3, 0x000008A4)
EndFunction

Function RefreshTruceNPCOutfit(Int aiActorLowId, Int aiOtftLowId)
    Actor ac = Game.GetFormFromFile(aiActorLowId, "NavidadEnElYermo.esp") as Actor
    Outfit ot = Game.GetFormFromFile(aiOtftLowId, "NavidadEnElYermo.esp") as Outfit
    If ac != None && ot != None
        ac.SetOutfit(ot)
    EndIf
EndFunction

Function SyncTomasCoolerDeliveryIfNeeded()
    If !bChispa1Done && GetStage() >= 120 && RegaloTomasItem != None
        ObjectReference cNew = Game.GetFormFromFile(0x00000B90, "NavidadEnElYermo.esp") as ObjectReference
        ObjectReference cOld = Game.GetFormFromFile(0x00000B50, "NavidadEnElYermo.esp") as ObjectReference
        If (cNew != None && cNew.GetItemCount(RegaloTomasItem) > 0) || (cOld != None && cOld.GetItemCount(RegaloTomasItem) > 0) || (TomasCoolerRef != None && TomasCoolerRef.GetItemCount(RegaloTomasItem) > 0)
            NotifyTomasGiftDelivered()
        EndIf
    EndIf
EndFunction

Function SyncMateoProgressIfNeeded()
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf
    If !bChispa2Done && iChispa2State < 2 && MecanismoCuerdaItem != None && akPlayer.GetItemCount(MecanismoCuerdaItem) > 0
        NotifyComponentPicked(MecanismoCuerdaItem)
    EndIf
EndFunction

Function MigratePhase1ClearingLayoutIfNeeded()
    ObjectReference tRef = Game.GetFormFromFile(0x00000B40, "NavidadEnElYermo.esp") as ObjectReference
    If tRef == None || tRef.GetPositionX() <= -38000.0
        Return
    EndIf
    MoveRefToCoord(0x00000B42, -37888.0, -11264.0, 1456.00, 0.0)
    MoveRefToCoord(0x00000B47, -37888.0, -11264.0, 1462.00, 0.0)
    MoveRefToCoord(0x00000B48, -37888.0, -11264.0, 1486.00, 0.0)
    MoveRefToCoord(0x00000B45, -37888.0, -11264.0, 1621.00, 0.0)
    MoveRefToCoord(0x00000B40, -38137.0, -11242.0, 1458.67, 85.94)
    MoveRefToCoord(0x00000B41, -38137.0, -11242.0, 1515.17, 85.94)
    MoveRefToCoord(0x00000B44, -38123.0, -11230.0, 1528.17, 0.0)
    MoveRefToCoord(0x00000B4A, -38034.0, -11473.0, 1454.88, 37.24)
    MoveRefToCoord(0x00000B49, -37820.0, -11520.0, 1451.75, 343.77)
    MoveRefToCoord(0x00000B46, -38108.0, -10949.0, 1476.14, 134.65)
    MoveRefToCoord(0x00000B43, -38043.0, -11009.0, 1473.62, 51.57)
    MoveRefToCoord(0x00000B19, -38092.0, -11359.0, 1452.47, 63.03)
    If GetStage() < 235 && SantaRef != None
        SantaRef.SetPosition(-38092.0, -11359.0, 1452.47)
        SantaRef.SetAngle(0.0, 0.0, 63.03)
        SantaRef.EvaluatePackage()
    EndIf
EndFunction

Function MigrateExteriorPhase0Position()
    ObjectReference doorExtFix = Game.GetFormFromFile(0x00000B0C, "NavidadEnElYermo.esp") as ObjectReference
    If doorExtFix != None && doorExtFix.GetPositionZ() > 1032.0
        doorExtFix.SetPosition(-30800.0, -13800.0, 1024.5)
    EndIf
    Bool needMove = False
    If ZonaSenalMapMarker && ZonaSenalMapMarker.GetPositionY() < -15500.0
        needMove = True
    ElseIf RadioClaraBeacon && RadioClaraBeacon.GetPositionY() < -15500.0
        needMove = True
    EndIf
    If !needMove
        Return
    EndIf
    If ZonaSenalMapMarker
        ZonaSenalMapMarker.SetPosition(-29200.0, -14200.0, 950.56)
    EndIf
    ObjectReference tgtRef = ZonaSenalTargetRef
    If tgtRef == None
        tgtRef = Game.GetFormFromFile(0x00000B09, "NavidadEnElYermo.esp") as ObjectReference
    EndIf
    If tgtRef
        tgtRef.SetPosition(-29200.0, -14200.0, 934.56)
    EndIf
    If RadioClaraBeacon
        RadioClaraBeacon.SetPosition(-30800.0, -13800.0, 1118.5)
    EndIf
    ObjectReference doorExt = Game.GetFormFromFile(0x00000B0C, "NavidadEnElYermo.esp") as ObjectReference
    If doorExt
        doorExt.SetPosition(-30800.0, -13800.0, 1024.5)
    EndIf
    ObjectReference extLamp = Game.GetFormFromFile(0x00000B0E, "NavidadEnElYermo.esp") as ObjectReference
    If extLamp
        extLamp.SetPosition(-30705.0, -13755.0, 1043.0)
    EndIf
    ObjectReference extTree = Game.GetFormFromFile(0x00000B0F, "NavidadEnElYermo.esp") as ObjectReference
    If extTree
        extTree.SetPosition(-30945.0, -13905.0, 1068.0)
    EndIf
    Debug.Trace("[NEY] MigrateExteriorPhase0Position completado a (-8, -4)")
EndFunction

Function EnsureClaraInsideRefuge()
    MigrateClaraRefugeLayoutIfNeeded()
    If GetStage() < 235 && ClaraRef != None && ClaraCampMarker != None
        If ClaraRef.GetParentCell() != ClaraCampMarker.GetParentCell()
            ClaraRef.StopCombat()
            ClaraRef.MoveTo(ClaraCampMarker)
            ClaraRef.EvaluatePackage()
        EndIf
    EndIf
EndFunction

Function ForceAliasRef(Quest akQ, Int aiAliasID, ObjectReference akTarget)
    If akQ == None || akTarget == None
        Return
    EndIf
    ReferenceAlias al = akQ.GetAlias(aiAliasID) as ReferenceAlias
    If al != None && al.GetReference() != akTarget
        al.ForceRefTo(akTarget)
    EndIf
EndFunction

Function ForceAllMainAliases()
    ForceAliasRef(Self, 0, ClaraRef)
    ForceAliasRef(Self, 1, SantaRef)
    ForceAliasRef(Self, 2, TomasRef)
    ForceAliasRef(Self, 3, MateoRef)
    ForceAliasRef(Self, 4, CalebRef)
    ForceAliasRef(Self, 5, MartaRef)
    ForceAliasRef(Self, 6, ClaraRadioRef)
    ForceAliasRef(Self, 7, ClaraTreeRef)
    ObjectReference pumpV2 = Game.GetFormFromFile(0x00000B91, "NavidadEnElYermo.esp") as ObjectReference
    If pumpV2 != None
        ForceAliasRef(Self, 8, pumpV2)
    Else
        ForceAliasRef(Self, 8, TomasPumpRef)
    EndIf
    ObjectReference coolerV2 = Game.GetFormFromFile(0x00000B90, "NavidadEnElYermo.esp") as ObjectReference
    If coolerV2 != None
        ForceAliasRef(Self, 9, coolerV2)
    Else
        ForceAliasRef(Self, 9, TomasCoolerRef)
    EndIf
    ForceAliasRef(Self, 10, FarolNavidadDCRef)
    ForceAliasRef(Self, 11, RadioClaraBeacon)
    ForceAliasRef(Self, 12, RadioSantaBeacon)
    If ZonaSenalTargetRef
        ForceAliasRef(Self, 13, ZonaSenalTargetRef)
    Else
        ForceAliasRef(Self, 13, ZonaSenalMapMarker)
    EndIf
    ForceAliasRef(Self, 14, ValvulaRef)
    ForceAliasRef(Self, 15, BombillaRef)
    ObjectReference mecV3 = Game.GetFormFromFile(0x00000BB3, "NavidadEnElYermo.esp") as ObjectReference
    If mecV3 == None
        mecV3 = MecanismoMateoRef
    EndIf
    ForceAliasRef(Self, 16, mecV3)
EndFunction

Function SilenceModRadioIfTuned(Float afFreq)
    If Game.IsPlayerRadioOn()
        Float curF = Game.GetPlayerRadioFrequency()
        If curF >= (afFreq - 0.25) && curF <= (afFreq + 0.25)
            Game.TurnPlayerRadioOn(False)
        EndIf
    EndIf
EndFunction

Function SyncActiveRadioStation()
    Scene scClara = RadioClaraScene
    If scClara == None
        scClara = Game.GetFormFromFile(0x00000869, "NavidadEnElYermo.esp") as Scene
    EndIf
    Scene scSanta = RadioSantaScene
    If scSanta == None
        scSanta = Game.GetFormFromFile(0x0000086B, "NavidadEnElYermo.esp") as Scene
    EndIf
    Int st = GetStage()
    If st < 40
        If RadioClaraBeacon && RadioClaraBeacon.IsDisabled()
            RadioClaraBeacon.EnableNoWait()
        EndIf
        If RadioClaraQuest
            If !RadioClaraQuest.IsRunning()
                RadioClaraQuest.Start()
            EndIf
            If RadioClaraQuest.GetStage() < 10
                RadioClaraQuest.SetStage(10)
            EndIf
            ForceAliasRef(RadioClaraQuest, 0, RadioClaraBeacon)
        EndIf
        If scClara && !scClara.IsPlaying()
            scClara.Start()
        EndIf
    ElseIf GetStageDone(40) && st < 60
        SilenceModRadioIfTuned(104.7)
        If scClara && scClara.IsPlaying()
            scClara.Stop()
        EndIf
        If RadioClaraQuest
            ReferenceAlias alClara = RadioClaraQuest.GetAlias(0) as ReferenceAlias
            If alClara != None && alClara.GetReference() != None
                alClara.Clear()
            EndIf
            If RadioClaraQuest.IsRunning()
                RadioClaraQuest.Stop()
            EndIf
        EndIf
        If RadioClaraBeacon && !RadioClaraBeacon.IsDisabled()
            RadioClaraBeacon.DisableNoWait()
        EndIf
        If F1CampEnableMarker && F1CampEnableMarker.IsDisabled()
            F1CampEnableMarker.Enable(True)
            RefreshSantaOutfit()
        EndIf
        If RadioSantaBeacon && RadioSantaBeacon.IsDisabled()
            RadioSantaBeacon.EnableNoWait()
        EndIf
        If RadioSantaQuest
            If !RadioSantaQuest.IsRunning()
                RadioSantaQuest.Start()
            EndIf
            If RadioSantaQuest.GetStage() < 10
                RadioSantaQuest.SetStage(10)
            EndIf
            ForceAliasRef(RadioSantaQuest, 0, RadioSantaBeacon)
        EndIf
        If scSanta && !scSanta.IsPlaying()
            scSanta.Start()
        EndIf
    Else
        SilenceModRadioIfTuned(104.7)
        SilenceModRadioIfTuned(106.3)
        If scSanta && scSanta.IsPlaying()
            scSanta.Stop()
        EndIf
        If RadioSantaQuest
            ReferenceAlias alSanta = RadioSantaQuest.GetAlias(0) as ReferenceAlias
            If alSanta != None && alSanta.GetReference() != None
                alSanta.Clear()
            EndIf
            If RadioSantaQuest.IsRunning()
                RadioSantaQuest.Stop()
            EndIf
        EndIf
    EndIf
EndFunction

Function EnsureQuestBootstrapped()
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf
    If !IsRunning()
        Start()
    EndIf
    RegisterForRemoteEvent(akPlayer, "OnLocationChange")
    RegisterForRemoteEvent(akPlayer, "OnPlayerLoadGame")
    RegisterForMenuOpenCloseEvent("PipboyMenu")

    ForceAllMainAliases()
    MigrateExteriorPhase0Position()
    MigratePhase0ItemsIfNeeded()
    MigratePhase2TomasLayoutIfNeeded()
    MigratePhase2MateoLayoutIfNeeded()
    MigratePhase2TruceLayoutIfNeeded()
    ForceAllMainAliases()
    SyncTomasCoolerDeliveryIfNeeded()
    SyncMateoProgressIfNeeded()
    EnsureClaraInsideRefuge()
    RefreshSantaOutfit()
    EnsureSantaNoGlasses()

    If bAreaMarked && ZonaSenalMapMarker
        ZonaSenalMapMarker.AddToMap(False)
    EndIf

    Int st = GetStage()
    If st == 0 && !GetStageDone(0)
        SetStage(0)
        SetObjectiveDisplayed(5, True)
        SetActive(True)
    ElseIf st == 180
        If F2C3TruceEnableMarker && F2C3TruceEnableMarker.IsDisabled()
            F2C3TruceEnableMarker.Enable(True)
        EndIf
        MigratePhase2TruceLayoutIfNeeded()
        SetObjectiveDisplayed(190, False)
        SetObjectiveDisplayed(190, True, True)
    ElseIf st == 220
        SetStage(230)
        st = 230
    ElseIf st == 235
        StageDiamondCityCastForArrival()
    EndIf

    SyncActiveRadioStation()
    SyncEpistemicGlobals()
    StopObsoleteScenesForStage(st)
    Debug.Trace("[NEY] EnsureQuestBootstrapped st=" + st + " RadioClaraRun=" + (RadioClaraQuest != None && RadioClaraQuest.IsRunning()) + " BeaconDis=" + (RadioClaraBeacon != None && RadioClaraBeacon.IsDisabled()))

    If st >= 10 && st < 30
        SyncPhase0Objectives()
    ElseIf st == 30 && !GetStageDone(40)
        StartTimer(5.0, iTimerF0Response)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf st == 40 && !GetStageDone(50)
        SetObjectiveDisplayed(60, False)
        SetObjectiveDisplayed(50, True)
    ElseIf st == 50 && !GetStageDone(60)
        SetObjectiveCompleted(50, True)
        SetObjectiveDisplayed(50, False)
        SetObjectiveDisplayed(60, True)
    EndIf

    If !GetStageDone(10) && st < 40
        If !bIntroNotified
            StartTimer(2.5, iTimerIntroNotify)
        EndIf
        If !bAreaMarked && bClaraVoicePlayed && fClaraVoiceStartTime <= 0.0
            UnlockClaraAreaMarker()
        EndIf
        If !bAreaMarked
            If !bClaraVoicePlayed
                StartTimer(0.5, iTimerClaraTuneWait)
            Else
                StartTimer(0.5, iTimerClaraVoiceTick)
            EndIf
        Else
            StartTimer(2.8, iTimerClaraSig)
            StartTimer(0.6, iTimerSignalBeep)
        EndIf
        StartTimer(2.0, iTimerProxCheck)
    ElseIf GetStageDone(50) && !GetStageDone(60)
        StartTimer(2.8, iTimerSantaSig)
        StartTimer(0.6, iTimerSignalBeep)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf GetStageDone(40) && !GetStageDone(60)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf st >= 80 && st < 280
        StartTimer(2.0, iTimerProxCheck)
    EndIf
EndFunction

Function StartClaraOneShotBroadcast(Actor akPlayer)
    If bClaraVoicePlayed || bAreaMarked || GetStage() >= 10 || akPlayer == None
        Return
    EndIf
    If Game.IsPlayerRadioOn() && Math.Abs(Game.GetPlayerRadioFrequency() - 104.7) < 0.25
        bClaraVoicePlayed = True
        CancelTimer(iTimerClaraTuneWait)
        fClaraVoiceElapsed = 0.0
        fClaraVoiceStartTime = Utility.GetCurrentRealTime()
        Sound sndVoice = SoundRadioClaraVoice
        If sndVoice == None
            sndVoice = Game.GetFormFromFile(0x00000876, "NavidadEnElYermo.esp") as Sound
        EndIf
        If sndVoice != None
            iClaraVoiceInst = sndVoice.Play(akPlayer)
        EndIf
        Debug.Trace("[NEY] StartClaraOneShotBroadcast inst=" + iClaraVoiceInst)
        StartTimer(0.5, iTimerClaraVoiceTick)
    EndIf
EndFunction

Function UnlockClaraAreaMarker()
    If bAreaMarked
        Return
    EndIf
    bAreaMarked = True
    bClaraVoicePlayed = True
    CancelTimer(iTimerClaraTuneWait)
    CancelTimer(iTimerClaraVoiceTick)
    ForceAllMainAliases()
    MigrateExteriorPhase0Position()
    If ZonaSenalMapMarker
        ZonaSenalMapMarker.AddToMap(False)
    EndIf
    SetObjectiveCompleted(5, True)
    If GetStage() < 10
        Actor akPlayer = Game.GetPlayer()
        If bZoneReached && RadioClaraBeacon && akPlayer && akPlayer.GetDistance(RadioClaraBeacon) > 6000.0
            bZoneReached = False
        EndIf
        If !bZoneReached
            SetObjectiveDisplayed(10, True, True)
        Else
            SetObjectiveDisplayed(15, True, True)
        EndIf
        SetActive(True)
        Debug.Notification("Zona marcada en el mapa: Colinas del Invierno.")
        If MsgClaraAreaMarked
            MsgClaraAreaMarked.Show()
        EndIf
    EndIf
    Debug.Trace("[NEY] UnlockClaraAreaMarker done bZoneReached=" + bZoneReached)
    StartTimer(2.5, iTimerClaraSig)
    StartTimer(0.6, iTimerSignalBeep)
EndFunction

Event OnMenuOpenCloseEvent(string asMenuName, bool abOpening)
    If asMenuName == "PipboyMenu"
        If abOpening
            If GetStage() < 10 && bClaraVoicePlayed && !bAreaMarked
                Float elOpen = fClaraVoiceElapsed
                If fClaraVoiceStartTime > 0.0
                    Float realEl = Utility.GetCurrentRealTime() - fClaraVoiceStartTime
                    If realEl > elOpen
                        elOpen = realEl
                    EndIf
                EndIf
                If elOpen >= 9.0
                    UnlockClaraAreaMarker()
                EndIf
            EndIf
        Else
            If GetStage() < 10 && !bClaraVoicePlayed && !bAreaMarked
                StartClaraOneShotBroadcast(Game.GetPlayer())
            EndIf
        EndIf
    EndIf
EndEvent

Event Actor.OnLocationChange(Actor akSender, Location akOldLoc, Location akNewLoc)
    If akSender != Game.GetPlayer()
        Return
    EndIf

    If IsPlayerInsideDiamondCity(akSender)
        Int st = GetStage()
        If st >= 235 && st < 240
            EnterDiamondCityFinale()
        ElseIf bDiamondCityChristmasActive
            StartTimer(0.5, iTimerDCBridge)
            If GetStageDone(260) && bPlayerLeftDCAfterReward && !bSantaDeparted
                CompleteSantaDeparture()
            EndIf
        EndIf
    Else
        StopDiamondCityNocheDePaz()
        bDCNochePazPlayedThisVisit = False
        If akOldLoc == DiamondCityLoc
            If GetStageDone(260) && !bSantaDeparted
                bPlayerLeftDCAfterReward = True
            EndIf
        EndIf
    EndIf
EndEvent

Event OnStageSet(int auiStageID, int auiItemID)
    If auiStageID == 10
        CancelTimer(iTimerClaraTuneWait)
        CancelTimer(iTimerClaraVoiceTick)
        CancelTimer(iTimerClaraSig)
        CancelTimer(iTimerSignalBeep)
        If iClaraVoiceInst > 0
            Sound.StopInstance(iClaraVoiceInst)
            iClaraVoiceInst = -1
        EndIf
        bClaraVoicePlayed = True
        bAreaMarked = True
        SetObjectiveCompleted(5, True)
        SetObjectiveCompleted(10, True)
        SetObjectiveCompleted(15, True)
        SetObjectiveCompleted(20, True)
        MigratePhase0ItemsIfNeeded()
        SyncPhase0Objectives()
    ElseIf auiStageID == 20
        MigratePhase0ItemsIfNeeded()
        SyncPhase0Objectives()
    ElseIf auiStageID == 30
        StopObsoleteScenesForStage(30)
        SetObjectiveCompleted(30, True)
        SetObjectiveDisplayed(30, False)
        SetObjectiveCompleted(35, True)
        SetObjectiveDisplayed(35, False)
        SetObjectiveCompleted(40, True)
        SetObjectiveDisplayed(40, False)
        SetObjectiveCompleted(45, True)
        SetObjectiveDisplayed(45, False)
        SetObjectiveCompleted(48, True)
        SetObjectiveDisplayed(48, False)
        StartTimer(67.0, iTimerF0Response)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf auiStageID == 40
        CancelTimer(iTimerF0Response)
        StopObsoleteScenesForStage(40)
        EnsureSantaNoGlasses()
        SyncActiveRadioStation()
        SetObjectiveDisplayed(60, False)
        SetObjectiveDisplayed(50, True, True)
        Debug.Notification("Nueva emisora detectada: Melodía del Norte (106.3 MHz)")
        If MsgRadioSantaFound
            MsgRadioSantaFound.Show()
        EndIf
        StartTimer(2.0, iTimerProxCheck)
    ElseIf auiStageID == 50
        StopObsoleteScenesForStage(50)
        SetObjectiveCompleted(50, True)
        SetObjectiveDisplayed(50, False)
        SetObjectiveDisplayed(60, True, True)
        StartTimer(2.8, iTimerSantaSig)
        StartTimer(0.6, iTimerSignalBeep)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf auiStageID == 60
        CancelTimer(iTimerSantaSig)
        CancelTimer(iTimerSignalBeep)
        StopObsoleteScenesForStage(60)
        SyncActiveRadioStation()
        If ClaroInviernoMapMarker
            ClaroInviernoMapMarker.AddToMap(True)
        EndIf
        SetObjectiveCompleted(50, True)
        SetObjectiveDisplayed(50, False)
        SetObjectiveCompleted(60, True)
        SetObjectiveDisplayed(60, False)
        SetObjectiveDisplayed(70, True)
    ElseIf auiStageID == 80
        SetObjectiveCompleted(70, True)
        Actor akPlayer = Game.GetPlayer()
        If akPlayer
            If CampanaTreguaItem && akPlayer.GetItemCount(CampanaTreguaItem) == 0
                akPlayer.AddItem(CampanaTreguaItem, 1, False)
            EndIf
            If AnotacionesSantaNote && akPlayer.GetItemCount(AnotacionesSantaNote) == 0
                akPlayer.AddItem(AnotacionesSantaNote, 1, False)
            EndIf
        EndIf
        SetObjectiveDisplayed(100, True)
        SetObjectiveDisplayed(140, True)
        StartTimer(2.0, iTimerProxCheck)
    ElseIf auiStageID == 100
        If iChispa1State < 1
            iChispa1State = 1
            SetObjectiveCompleted(100, True)
            SetObjectiveDisplayed(110, True)
        EndIf
    ElseIf auiStageID == 120
        If iChispa1State < 3
            iChispa1State = 3
            SetObjectiveCompleted(120, True)
            Actor akPlayer = Game.GetPlayer()
            If akPlayer && RegaloTomasItem && akPlayer.GetItemCount(RegaloTomasItem) == 0
                akPlayer.AddItem(RegaloTomasItem, 1, False)
            EndIf
            SetObjectiveDisplayed(130, True)
        EndIf
    ElseIf auiStageID == 140
        If iChispa2State < 1
            iChispa2State = 1
            SetObjectiveCompleted(140, True)
            SetObjectiveDisplayed(150, True)
        EndIf
    ElseIf auiStageID == 160
        NotifyMateoFinished()
    ElseIf auiStageID == 170
        If !bChispa2Done
            iChispa2State = 4
            bChispa2Done = True
            SetObjectiveCompleted(160, True)
            Actor akPlayer = Game.GetPlayer()
            If akPlayer && CajaMusicaClaraItem && akPlayer.GetItemCount(CajaMusicaClaraItem) == 0
                akPlayer.AddItem(CajaMusicaClaraItem, 1, False)
            EndIf
            CheckBothChispasCompleted()
        EndIf
    ElseIf auiStageID == 180
        StartTruceApproach()
    ElseIf auiStageID == 202
        SetObjectiveCompleted(195, True)
    ElseIf auiStageID == 204
        SetObjectiveCompleted(196, True)
    ElseIf auiStageID == 206
        SetObjectiveCompleted(195, True)
        Actor akP206 = Game.GetPlayer()
        If akP206 && ProvisionesSantaItem && akP206.GetItemCount(ProvisionesSantaItem) > 0
            akP206.RemoveItem(ProvisionesSantaItem, 1, True)
        EndIf
        Debug.Notification("Has entregado las medicinas de Nicolás al chico enfermo. Ahora habla con Marta en la caravana del este.")
    ElseIf auiStageID == 210
        ResolveTruce(True)
    ElseIf auiStageID == 220
        SetObjectiveCompleted(220, True)
        SetObjectiveDisplayed(230, True)
        If ClaraCampMarker && ClaraRef
            ClaraRef.MoveTo(ClaraCampMarker)
        EndIf
        SetStage(230)
    ElseIf auiStageID == 235
        StageDiamondCityCastForArrival()
        SetObjectiveCompleted(230, True)
        SetObjectiveDisplayed(240, True)
    ElseIf auiStageID == 250
        SetObjectiveCompleted(250, True)
        SetObjectiveDisplayed(250, False)
        PlayMusicBoxLullaby()
        SetObjectiveDisplayed(260, True, True)
    ElseIf auiStageID == 260
        SetObjectiveCompleted(250, True)
        SetObjectiveDisplayed(250, False)
        SetObjectiveCompleted(260, True)
        SetObjectiveDisplayed(260, False)
        Actor akPlayer = Game.GetPlayer()
        If akPlayer
            If DespedidaSantaNote && akPlayer.GetItemCount(DespedidaSantaNote) == 0
                akPlayer.AddItem(DespedidaSantaNote, 1, False)
            EndIf
            Form farolKeepsake = FarolEsperanzaItem
            If farolKeepsake == None
                farolKeepsake = Game.GetFormFromFile(0x00000836, "NavidadEnElYermo.esp")
            EndIf
            If farolKeepsake != None && akPlayer.GetItemCount(farolKeepsake) == 0
                akPlayer.AddItem(farolKeepsake, 1, False)
            EndIf
        EndIf
        If FarolNavidadDCRef
            FarolNavidadDCRef.Enable(True)
            If FarolNavidadDCRef.Is3DLoaded()
                FarolNavidadDCRef.SetMotionType(FarolNavidadDCRef.Motion_Keyframed, False)
            EndIf
        EndIf
        If MsgRewardUnlocked
            MsgRewardUnlocked.Show()
        EndIf
        SetObjectiveDisplayed(280, True)
    EndIf
    StopObsoleteScenesForStage(auiStageID)
    SyncEpistemicGlobals()
EndEvent

Event OnTimer(int aiTimerID)
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf

    If aiTimerID == iTimerIntroNotify
        If !bIntroNotified && GetStage() < 10
            If Utility.IsInMenuMode()
                StartTimer(1.5, iTimerIntroNotify)
            Else
                bIntroNotified = True
                ForceAllMainAliases()
                EnsureClaraInsideRefuge()
                SyncActiveRadioStation()
                SetActive(True)
                If !bAreaMarked
                    SetObjectiveDisplayed(5, True, True)
                    Debug.Notification("Nueva emisora detectada: Señal invernal débil (104.7 MHz)")
                    If MsgRadioClaraFound
                        MsgRadioClaraFound.Show()
                    EndIf
                    If !bClaraVoicePlayed
                        StartTimer(0.5, iTimerClaraTuneWait)
                    EndIf
                EndIf
            EndIf
        EndIf

    ElseIf aiTimerID == iTimerClaraTuneWait
        If GetStage() < 10 && !bClaraVoicePlayed && !bAreaMarked
            StartClaraOneShotBroadcast(akPlayer)
            If !bClaraVoicePlayed
                StartTimer(0.5, iTimerClaraTuneWait)
            EndIf
        EndIf

    ElseIf aiTimerID == iTimerClaraVoiceTick
        If GetStage() < 10 && !bAreaMarked
            fClaraVoiceElapsed += 0.5
            Float elapsed = fClaraVoiceElapsed
            If fClaraVoiceStartTime > 0.0
                Float realElT = Utility.GetCurrentRealTime() - fClaraVoiceStartTime
                If realElT > elapsed
                    elapsed = realElT
                EndIf
            EndIf
            If Game.IsPlayerRadioOn() && Math.Abs(Game.GetPlayerRadioFrequency() - 104.7) < 0.25
                If elapsed >= 20.0
                    UnlockClaraAreaMarker()
                Else
                    StartTimer(0.5, iTimerClaraVoiceTick)
                EndIf
            Else
                If iClaraVoiceInst > 0
                    Sound.StopInstance(iClaraVoiceInst)
                    iClaraVoiceInst = -1
                EndIf
                If elapsed >= 6.0
                    UnlockClaraAreaMarker()
                Else
                    bClaraVoicePlayed = False
                    fClaraVoiceElapsed = 0.0
                    fClaraVoiceStartTime = 0.0
                    StartTimer(0.5, iTimerClaraTuneWait)
                EndIf
            EndIf
        EndIf

    ElseIf aiTimerID == iTimerClaraSig
        If GetStage() < 10 && bAreaMarked && RadioClaraBeacon
            Float nextT = 2.8
            If akPlayer.IsInInterior()
                nextT = 4.0
            Else
                Float dist = akPlayer.GetDistance(RadioClaraBeacon)
                If dist > 6000.0
                    nextT = 5.0
                    If akPlayer.GetWorldspace() == CommonwealthWorld && Game.IsPlayerRadioOn()
                        Float freqFar = Game.GetPlayerRadioFrequency()
                        If Math.Abs(freqFar - 104.7) < 0.25 && !bTooFarNotified
                            bTooFarNotified = True
                            If MsgSigClaraTooFar
                                MsgSigClaraTooFar.Show()
                            EndIf
                        EndIf
                    EndIf
                Else
                    Float strength = ((6000.0 - dist) / 6000.0) * 100.0
                    If strength < 1.0
                        strength = 1.0
                    ElseIf strength > 100.0
                        strength = 100.0
                    EndIf
                    If akPlayer.GetWorldspace() == CommonwealthWorld && Game.IsPlayerRadioOn()
                        Float freq = Game.GetPlayerRadioFrequency()
                        If Math.Abs(freq - 104.7) < 0.25
                            If dist < 600.0
                                If MsgSigClaraNear
                                    MsgSigClaraNear.Show(strength)
                                EndIf
                            Else
                                If MsgSigClaraFar
                                    MsgSigClaraFar.Show(strength)
                                EndIf
                            EndIf
                        EndIf
                    EndIf
                    If dist < 1800.0
                        nextT = 2.0
                    EndIf
                EndIf
            EndIf
            StartTimer(nextT, iTimerClaraSig)
        EndIf

    ElseIf aiTimerID == iTimerSantaSig
        If GetStageDone(40) && GetStage() < 60 && RadioSantaBeacon
            Float distS = akPlayer.GetDistance(RadioSantaBeacon)
            Float maxDS = 16000.0
            Float strS = ((maxDS - distS) / maxDS) * 100.0
            If strS < 0.0
                strS = 0.0
            ElseIf strS > 100.0
                strS = 100.0
            EndIf
            If distS >= 600.0 && akPlayer.GetWorldspace() == CommonwealthWorld && !akPlayer.IsInInterior() && Game.IsPlayerRadioOn()
                Float freqS = Game.GetPlayerRadioFrequency()
                If Math.Abs(freqS - 106.3) < 0.25
                    If distS < 2200.0
                        If MsgSigSantaNear
                            MsgSigSantaNear.Show(strS)
                        EndIf
                    Else
                        If MsgSigSantaFar
                            MsgSigSantaFar.Show(strS)
                        EndIf
                    EndIf
                EndIf
            EndIf
            Float nextTS = 2.8
            If distS < 2200.0
                nextTS = 2.2
            EndIf
            StartTimer(nextTS, iTimerSantaSig)
        EndIf

    ElseIf aiTimerID == iTimerSignalBeep
        If GetStage() < 10 && bAreaMarked && RadioClaraBeacon
            Float nextBeep = 1.5
            If akPlayer.GetWorldspace() == CommonwealthWorld && !akPlayer.IsInInterior() && Game.IsPlayerRadioOn()
                Float freqB = Game.GetPlayerRadioFrequency()
                If Math.Abs(freqB - 104.7) < 0.25
                    Float distB = akPlayer.GetDistance(RadioClaraBeacon)
                    If distB <= 350.0
                        If SoundPingHigh
                            SoundPingHigh.Play(akPlayer)
                        EndIf
                        nextBeep = 0.22
                    ElseIf distB <= 750.0
                        If SoundPingHigh
                            SoundPingHigh.Play(akPlayer)
                        EndIf
                        nextBeep = 0.40
                    ElseIf distB <= 1800.0
                        If SoundPingMid
                            SoundPingMid.Play(akPlayer)
                        EndIf
                        nextBeep = 0.65
                    ElseIf distB <= 3500.0
                        If SoundPingMid
                            SoundPingMid.Play(akPlayer)
                        EndIf
                        nextBeep = 1.10
                    ElseIf distB <= 6000.0
                        If SoundPingLow
                            SoundPingLow.Play(akPlayer)
                        EndIf
                        nextBeep = 1.75
                    EndIf
                EndIf
            EndIf
            StartTimer(nextBeep, iTimerSignalBeep)
        ElseIf GetStageDone(40) && GetStage() < 60 && RadioSantaBeacon
            Float nextBeepS = 1.5
            If akPlayer.GetWorldspace() == CommonwealthWorld && !akPlayer.IsInInterior() && Game.IsPlayerRadioOn()
                Float freqBS = Game.GetPlayerRadioFrequency()
                If Math.Abs(freqBS - 106.3) < 0.25
                    Float distBS = akPlayer.GetDistance(RadioSantaBeacon)
                    If distBS <= 1200.0
                        If SoundPingHigh
                            SoundPingHigh.Play(akPlayer)
                        EndIf
                        nextBeepS = 0.30
                    ElseIf distBS <= 3500.0
                        If SoundPingHigh
                            SoundPingHigh.Play(akPlayer)
                        EndIf
                        nextBeepS = 0.55
                    ElseIf distBS <= 8500.0
                        If SoundPingMid
                            SoundPingMid.Play(akPlayer)
                        EndIf
                        nextBeepS = 0.95
                    ElseIf distBS <= 16000.0
                        If SoundPingLow
                            SoundPingLow.Play(akPlayer)
                        EndIf
                        nextBeepS = 1.70
                    EndIf
                EndIf
            EndIf
            StartTimer(nextBeepS, iTimerSignalBeep)
        EndIf

    ElseIf aiTimerID == iTimerDCBridge
        ; Esperar siempre 0.5s tras DmndHolidayHandlerScript.OnLoad()
        If bDiamondCityChristmasActive
            If DmndChristmasEnableMarker
                DmndChristmasEnableMarker.Enable(True)
            EndIf
            If IsPlayerInsideDiamondCity(akPlayer)
                PlayDiamondCityNocheDePaz(False)
            EndIf
        EndIf

    ElseIf aiTimerID == iTimerF0Response
        TriggerSantaResponse()

    ElseIf aiTimerID == iTimerSceneGuard
        StopObsoleteScenesForStage(GetStage())

    ElseIf aiTimerID == iTimerProxCheck
        CheckProximityMilestones(akPlayer)
        If GetStage() < 280
            StartTimer(2.0, iTimerProxCheck)
        EndIf
    EndIf
EndEvent

Function CheckProximityMilestones(Actor akPlayer)
    Int st = GetStage()
    StopObsoleteScenesForStage(st)
    EnsureClaraInsideRefuge()

    If st < 10
        If !bZoneReached
            Bool inZona = (ZonaSenalMapMarker != None && akPlayer.GetDistance(ZonaSenalMapMarker) < 4200.0) || (RadioClaraBeacon != None && akPlayer.GetDistance(RadioClaraBeacon) < 5500.0)
            If inZona
                bZoneReached = True
                If !bAreaMarked
                    bAreaMarked = True
                    bClaraVoicePlayed = True
                    CancelTimer(iTimerClaraTuneWait)
                    CancelTimer(iTimerClaraVoiceTick)
                    If iClaraVoiceInst > 0
                        Sound.StopInstance(iClaraVoiceInst)
                        iClaraVoiceInst = -1
                    EndIf
                    StartTimer(2.5, iTimerClaraSig)
                    StartTimer(0.6, iTimerSignalBeep)
                EndIf
                SetObjectiveCompleted(5, True)
                SetObjectiveCompleted(10, True)
                If ZonaSenalMapMarker
                    ZonaSenalMapMarker.AddToMap(True)
                EndIf
                SetObjectiveDisplayed(15, True, True)
                Debug.Notification("Has entrado en la zona de la señal: sintoniza 104.7 MHz para localizar el transmisor.")
            EndIf
        EndIf
        If (RadioClaraBeacon && akPlayer.GetDistance(RadioClaraBeacon) < 650.0) || (ClaraRef && akPlayer.GetParentCell() == ClaraRef.GetParentCell())
            bZoneReached = True
            bAreaMarked = True
            bClaraVoicePlayed = True
            CancelTimer(iTimerClaraTuneWait)
            CancelTimer(iTimerClaraVoiceTick)
            If iClaraVoiceInst > 0
                Sound.StopInstance(iClaraVoiceInst)
                iClaraVoiceInst = -1
            EndIf
            SetObjectiveCompleted(5, True)
            SetObjectiveCompleted(10, True)
            SetObjectiveCompleted(15, True)
            SetObjectiveDisplayed(20, True)
        EndIf
    EndIf

    If st >= 40 && st < 60 && SantaRef && akPlayer.GetDistance(SantaRef) < 450.0
        SetStage(60)
    EndIf

    If st >= 180 && st < 190 && SantaTruceMarker
        If !bSantaMovedToTruce && SantaRef
            Bool farClear = (SantaClearMarker != None && akPlayer.GetDistance(SantaClearMarker) > 900.0)
            If farClear || akPlayer.GetDistance(SantaTruceMarker) < 2200.0
                bSantaMovedToTruce = True
                SantaRef.MoveTo(SantaTruceMarker)
                SantaRef.EvaluatePackage()
            EndIf
        EndIf
        If akPlayer.GetDistance(SantaTruceMarker) < 1800.0
            If !bSantaMovedToTruce && SantaRef
                bSantaMovedToTruce = True
                SantaRef.MoveTo(SantaTruceMarker)
                SantaRef.EvaluatePackage()
            EndIf
            SetStage(190)
            SetObjectiveCompleted(190, True)
            SetObjectiveDisplayed(195, True)
            SetObjectiveDisplayed(196, True)
            SetObjectiveDisplayed(200, True)
            SetStage(200)
        EndIf
    EndIf

    If st >= 235 && st < 240 && IsPlayerInsideDiamondCity(akPlayer)
        EnterDiamondCityFinale()
    EndIf
EndFunction

Function SyncPhase0Objectives()
    Int st = GetStage()
    Actor akPlayer = Game.GetPlayer()
    If st < 10 || st >= 30 || akPlayer == None
        Return
    EndIf
    Bool hasValve = (ValvulaItem != None && akPlayer.GetItemCount(ValvulaItem) > 0)
    Bool hasBulb = (BombillaItem != None && akPlayer.GetItemCount(BombillaItem) > 0)

    If bRadioRepaired
        SetObjectiveCompleted(30, True)
        SetObjectiveCompleted(40, True)
    ElseIf hasValve
        SetObjectiveCompleted(30, True)
        SetObjectiveDisplayed(40, True)
    Else
        SetObjectiveDisplayed(30, True)
    EndIf

    If bTreeLit
        SetObjectiveCompleted(35, True)
        SetObjectiveCompleted(45, True)
    ElseIf hasBulb
        SetObjectiveCompleted(35, True)
        SetObjectiveDisplayed(45, True)
    Else
        SetObjectiveDisplayed(35, True)
    EndIf

    If bRadioRepaired && bTreeLit
        If st < 20
            SetStage(20)
        EndIf
        SetObjectiveDisplayed(48, True, True)
    EndIf
EndFunction

Function CheckPhase0Components()
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf
    Int st = GetStage()
    If st >= 10 && st < 30
        SyncPhase0Objectives()
        Bool hasValve = (ValvulaItem != None && akPlayer.GetItemCount(ValvulaItem) > 0)
        Bool hasBulb = (BombillaItem != None && akPlayer.GetItemCount(BombillaItem) > 0)
        If st == 10 && hasValve && hasBulb
            SetStage(20)
        EndIf
    EndIf
EndFunction

Function NotifyComponentPicked(Form akBaseItem)
    CheckPhase0Components()
    If akBaseItem == MecanismoCuerdaItem && iChispa2State < 2
        iChispa2State = 2
        SetObjectiveCompleted(150, True)
        SetObjectiveDisplayed(150, False)
        SetObjectiveDisplayed(155, True)
        SyncEpistemicGlobals()
    EndIf
EndFunction

Function NotifyRadioRepaired()
    bRadioRepaired = True
    SyncPhase0Objectives()
    SyncEpistemicGlobals()
EndFunction

Function NotifyTreeLit()
    bTreeLit = True
    If F0LitEnableMarker
        F0LitEnableMarker.Enable(True)
    EndIf
    SyncPhase0Objectives()
    SyncEpistemicGlobals()
EndFunction

Function NotifyRadioEmitted()
    bRadioEmitted = True
    StopObsoleteScenesForStage(30)
    StartTimer(1.0, iTimerSceneGuard)
    If GetStage() < 30
        SetStage(30)
    EndIf
EndFunction

Function TriggerSantaResponse()
    If !GetStageDone(40)
        SetStage(40)
    EndIf
EndFunction

Function NotifyPumpRepaired()
    StopSceneByLowId(0x00000864)
    If iChispa1State < 2
        iChispa1State = 2
        If GetStage() < 110
            SetStage(110)
        EndIf
        SetObjectiveCompleted(100, True)
        SetObjectiveCompleted(110, True)
        SetObjectiveDisplayed(120, True)
        SyncEpistemicGlobals()
    EndIf
EndFunction

Function NotifyTomasGiftDelivered()
    If !bChispa1Done
        bChispa1Done = True
        iChispa1State = 4
        SetObjectiveCompleted(130, True)
        SetObjectiveDisplayed(130, False)
        CheckBothChispasCompleted()
        SyncEpistemicGlobals()
    ElseIf IsObjectiveDisplayed(130)
        SetObjectiveCompleted(130, True)
        SetObjectiveDisplayed(130, False)
    EndIf
EndFunction

Function PlayMusicBoxLullaby()
    StopDiamondCityNocheDePaz()
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf
    Sound snd = SoundCajaMusica
    If snd == None
        snd = Game.GetFormFromFile(0x00000886, "NavidadEnElYermo.esp") as Sound
    EndIf
    If snd != None
        snd.Play(akPlayer)
    EndIf
EndFunction

Function NotifyMateoFinished()
    StopSceneByLowId(0x00000865)
    StopSceneByLowId(0x0000088E)
    If iChispa2State < 3
        iChispa2State = 3
        Actor akPlayer = Game.GetPlayer()
        If akPlayer && MecanismoCuerdaItem && akPlayer.GetItemCount(MecanismoCuerdaItem) > 0
            akPlayer.RemoveItem(MecanismoCuerdaItem, 1, True)
        EndIf
        PlayMusicBoxLullaby()
        Debug.Notification("La caja de música de estrellas vuelve a sonar con una suave melodía de nana.")
        SetObjectiveCompleted(140, True)
        SetObjectiveCompleted(150, True)
        SetObjectiveDisplayed(150, False)
        SetObjectiveCompleted(155, True)
        SetObjectiveDisplayed(155, False)
        SetObjectiveDisplayed(160, True)
        SyncEpistemicGlobals()
    EndIf
EndFunction

Function CheckBothChispasCompleted()
    If bChispa1Done && bChispa2Done && GetStage() < 180
        SetObjectiveDisplayed(180, True)
    EndIf
EndFunction

Function StartTruceApproach()
    If F2C3TruceEnableMarker
        F2C3TruceEnableMarker.Enable(True)
    EndIf
    MigratePhase2TruceLayoutIfNeeded()
    Actor akPlayer = Game.GetPlayer()
    If akPlayer && ProvisionesSantaItem && akPlayer.GetItemCount(ProvisionesSantaItem) == 0
        akPlayer.AddItem(ProvisionesSantaItem, 1, False)
    EndIf
    SetObjectiveCompleted(180, True)
    SetObjectiveDisplayed(190, True, True)
EndFunction

Function ResolveTruce(Bool abPure)
    If GetStage() >= 220
        Return
    EndIf
    bTreguaPura = abPure
    Actor akPlayer = Game.GetPlayer()
    If akPlayer && ProvisionesSantaItem && akPlayer.GetItemCount(ProvisionesSantaItem) > 0
        akPlayer.RemoveItem(ProvisionesSantaItem, 1, True)
    EndIf
    If CalebRef
        CalebRef.StopCombat()
        CalebRef.EvaluatePackage()
    EndIf
    If MartaRef
        MartaRef.StopCombat()
        MartaRef.EvaluatePackage()
    EndIf
    SetObjectiveCompleted(190, True)
    SetObjectiveCompleted(195, True)
    SetObjectiveCompleted(196, True)
    SetObjectiveCompleted(200, True)
    SetObjectiveDisplayed(220, True)
    SyncEpistemicGlobals()
EndFunction

Function EnterDiamondCityFinale()
    bDiamondCityChristmasActive = True
    bDCNochePazPlayedThisVisit = False
    SyncEpistemicGlobals()
    EnsureDCChristmasHelloRunning()
    If F3DCFinaleEnableMarker
        F3DCFinaleEnableMarker.Enable(True)
    EndIf
    If SantaRef && SantaDCMarker
        SantaRef.MoveTo(SantaDCMarker)
    EndIf
    If ClaraRef && ClaraDCMarker
        ClaraRef.MoveTo(ClaraDCMarker)
    EndIf
    If TomasRef && TomasDCMarker
        TomasRef.MoveTo(TomasDCMarker)
    EndIf
    If MateoRef && MateoDCMarker
        MateoRef.MoveTo(MateoDCMarker)
    EndIf
    If CartaCalebRef
        If bTreguaPura
            CartaCalebRef.Enable(True)
        Else
            CartaCalebRef.Disable(False)
        EndIf
    EndIf
    If FarolNavidadDCRef
        FarolNavidadDCRef.Enable(True)
        If FarolNavidadDCRef.Is3DLoaded()
            FarolNavidadDCRef.SetMotionType(FarolNavidadDCRef.Motion_Keyframed, False)
        EndIf
    EndIf
    If SoundMilagroDC
        SoundMilagroDC.Play(Game.GetPlayer())
    EndIf
    SetStage(240)
    SetObjectiveCompleted(240, True)
    SetObjectiveDisplayed(250, True, True)
    StartTimer(0.5, iTimerDCBridge)
EndFunction

Function ToggleDiamondCityLights()
    bDiamondCityChristmasActive = !bDiamondCityChristmasActive
    SyncEpistemicGlobals()
    If bDiamondCityChristmasActive
        EnsureDCChristmasHelloRunning()
    EndIf
    If DmndChristmasEnableMarker
        If bDiamondCityChristmasActive
            DmndChristmasEnableMarker.Enable(True)
            PlayDiamondCityNocheDePaz(True)
            If MsgDCLightsOn
                MsgDCLightsOn.Show()
            EndIf
        Else
            DmndChristmasEnableMarker.Disable(True)
            StopDiamondCityNocheDePaz()
            If MsgDCLightsOff
                MsgDCLightsOff.Show()
            EndIf
        EndIf
    EndIf
EndFunction

Function CompleteSantaDeparture()
    bSantaDeparted = True
    If SantaRef
        SantaRef.Disable(False)
    EndIf
    If DespedidaArbolRef
        DespedidaArbolRef.Enable(True)
    EndIf
    SetStage(280)
    SetObjectiveCompleted(280, True)
    SetStage(300)
    CompleteQuest()
EndFunction
