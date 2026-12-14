Scriptname NEY_MecanismoActiScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
MiscObject Property MecanismoItem Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef == Game.GetPlayer()
        If MecanismoItem != None
            akActionRef.AddItem(MecanismoItem, 1, False)
        EndIf
        DisableNoWait()
        If MainQuest != None
            MainQuest.NotifyComponentPicked(MecanismoItem)
        EndIf
    EndIf
EndEvent
