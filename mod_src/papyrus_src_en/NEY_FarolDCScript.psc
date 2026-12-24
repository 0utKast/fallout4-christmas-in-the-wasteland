Scriptname NEY_FarolDCScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const

Function LockStaticHavok()
    If Is3DLoaded()
        SetMotionType(Motion_Keyframed, False)
    EndIf
EndFunction

Event OnInit()
    LockStaticHavok()
EndEvent

Event OnLoad()
    LockStaticHavok()
EndEvent

Event OnCellLoad()
    LockStaticHavok()
EndEvent

Event OnReset()
    LockStaticHavok()
EndEvent

Event OnActivate(ObjectReference akActionRef)
    LockStaticHavok()
    If akActionRef != Game.GetPlayer()
        Return
    EndIf
    If MainQuest
        MainQuest.ToggleDiamondCityLights()
    EndIf
EndEvent
