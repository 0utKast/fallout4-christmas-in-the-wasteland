Scriptname NEY_TomasPumpScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
Message Property MsgPumpRepaired Auto Const

Bool bRepaired = False

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf
    If bRepaired
        Return
    EndIf
    bRepaired = True
    MainQuest.NotifyPumpRepaired()
    If MsgPumpRepaired
        MsgPumpRepaired.Show()
    EndIf
EndEvent
