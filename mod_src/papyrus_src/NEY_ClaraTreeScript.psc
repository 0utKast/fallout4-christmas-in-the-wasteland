Scriptname NEY_ClaraTreeScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
MiscObject Property BombillaItem Auto Const
Message Property MsgNeedBulb Auto Const
Message Property MsgTreeLit Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf

    If MainQuest.bTreeLit
        Return
    EndIf

    Actor akPlayer = Game.GetPlayer()
    If BombillaItem != None && akPlayer.GetItemCount(BombillaItem) > 0
        akPlayer.RemoveItem(BombillaItem, 1, True)
        MainQuest.NotifyTreeLit()
        If MainQuest.bRadioRepaired
            If MsgTreeLit
                MsgTreeLit.Show()
            EndIf
        Else
            Debug.Notification("Has encendido el árbol de Clara. Ahora repara el radioaficionado con la válvula intacta.")
        EndIf
    Else
        If MsgNeedBulb
            MsgNeedBulb.Show()
        EndIf
    EndIf
EndEvent
