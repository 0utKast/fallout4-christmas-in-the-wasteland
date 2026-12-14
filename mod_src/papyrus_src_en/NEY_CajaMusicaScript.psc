Scriptname NEY_CajaMusicaScript extends ObjectReference

NEY_MainQuestScript Property MainQuest Auto Const
Sound Property SoundCajaMusica Auto Const

Event OnActivate(ObjectReference akActionRef)
    If akActionRef != Game.GetPlayer()
        Return
    EndIf
    If MainQuest != None && (MainQuest.GetStage() >= 160 || MainQuest.bChispa2Done)
        Sound snd = SoundCajaMusica
        If snd == None
            snd = Game.GetFormFromFile(0x00000886, "NavidadEnElYermo.esp") as Sound
        EndIf
        If snd != None
            snd.Play(akActionRef)
        EndIf
        Debug.Notification("The starlight music box plays a gentle lullaby.")
    Else
        Debug.Notification("The star-painted music box has a broken wind-up mechanism.")
    EndIf
EndEvent
