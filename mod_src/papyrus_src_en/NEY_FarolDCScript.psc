Scriptname NEY_FarolDCScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf
    If MainQuest
        MainQuest.ToggleDiamondCityLights()
    EndIf
EndEvent
