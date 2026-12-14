Scriptname NEY_QuestItemPickupScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const

Function LockInPlaceIfWorld()
    If GetContainer() == None && Is3DLoaded()
        SetMotionType(Motion_Keyframed, False)
    EndIf
EndFunction

Event OnLoad()
    LockInPlaceIfWorld()
EndEvent

Event OnCellAttach()
    LockInPlaceIfWorld()
EndEvent

Event OnContainerChanged(ObjectReference akNewContainer, ObjectReference akOldContainer)
    If akNewContainer == Game.GetPlayer() && MainQuest
        MainQuest.NotifyComponentPicked(GetBaseObject())
    EndIf
EndEvent
