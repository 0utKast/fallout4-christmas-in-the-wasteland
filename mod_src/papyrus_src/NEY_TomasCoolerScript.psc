Scriptname NEY_TomasCoolerScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
MiscObject Property RegaloTomasItem Auto Const
Message Property MsgGiftDelivered Auto Const
Message Property MsgCoolerDeposit Auto Const

Function SetupCooler()
    If RegaloTomasItem != None
        AddInventoryEventFilter(RegaloTomasItem)
    EndIf
    BlockActivation(True, False)
EndFunction

Event OnInit()
    SetupCooler()
EndEvent

Event OnLoad()
    SetupCooler()
EndEvent

Event OnCellAttach()
    SetupCooler()
EndEvent

Event OnActivate(ObjectReference akActionRef)
    Actor akPlayer = Game.GetPlayer()
    If akActionRef == akPlayer && akPlayer != None
        If MainQuest != None && !MainQuest.bChispa1Done && RegaloTomasItem != None && akPlayer.GetItemCount(RegaloTomasItem) > 0 && MsgCoolerDeposit != None
            Int btn = MsgCoolerDeposit.Show()
            If btn == 0
                akPlayer.RemoveItem(RegaloTomasItem, 1, True, Self)
                MainQuest.NotifyTomasGiftDelivered()
                If MsgGiftDelivered
                    MsgGiftDelivered.Show()
                EndIf
            ElseIf btn == 1
                Activate(akActionRef, True)
            EndIf
        Else
            Activate(akActionRef, True)
        EndIf
    EndIf
EndEvent

Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
    If akBaseItem == RegaloTomasItem && MainQuest != None && !MainQuest.bChispa1Done
        MainQuest.NotifyTomasGiftDelivered()
        If MsgGiftDelivered
            MsgGiftDelivered.Show()
        EndIf
    EndIf
EndEvent
