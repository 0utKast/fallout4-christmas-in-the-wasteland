Scriptname NEY_LibroListaScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
Message Property MsgListaBefore Auto Const
Message Property MsgListaAfter Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf

    If MainQuest && MainQuest.GetStage() >= 220
        If MsgListaAfter
            MsgListaAfter.Show()
        EndIf
    Else
        If MsgListaBefore
            MsgListaBefore.Show()
        EndIf
    EndIf
EndEvent
