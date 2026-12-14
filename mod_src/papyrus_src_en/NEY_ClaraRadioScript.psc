Scriptname NEY_ClaraRadioScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
MiscObject Property ValvulaItem Auto Const
Message Property MsgNeedValve Auto Const
Message Property MsgRepaired Auto Const
Message Property MsgEmitted Auto Const
Sound Property SoundNanaRef Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf

    Actor akPlayer = Game.GetPlayer()
    If !MainQuest.bRadioRepaired
        Bool hasValve = (ValvulaItem != None && akPlayer.GetItemCount(ValvulaItem) > 0)
        If hasValve
            akPlayer.RemoveItem(ValvulaItem, 1, True)
            MainQuest.NotifyRadioRepaired()
            If MainQuest.bTreeLit
                Debug.Notification("You repaired the transmitter. Everything is ready: activate the ham radio again to broadcast the tape.")
            ElseIf MsgRepaired
                MsgRepaired.Show()
            EndIf
            Return
        Else
            If MsgNeedValve
                MsgNeedValve.Show()
            EndIf
            Return
        EndIf
    EndIf

    If !MainQuest.bTreeLit
        If MsgRepaired
            MsgRepaired.Show()
        EndIf
        Return
    EndIf

    If !MainQuest.bRadioEmitted
        MainQuest.NotifyRadioEmitted()
        If SoundNanaRef
            SoundNanaRef.Play(Self)
        EndIf
        Debug.Notification("Broadcasting Clara's mother's tape over the air... Listen until the end.")
    ElseIf MainQuest.GetStage() == 30
        Debug.Notification("Clara's mother's tape is already broadcasting...")
    EndIf
EndEvent
