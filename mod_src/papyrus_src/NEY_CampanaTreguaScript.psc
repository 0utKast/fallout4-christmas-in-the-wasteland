Scriptname NEY_CampanaTreguaScript extends ActiveMagicEffect

NEY_MainQuestScript Property MainQuest Auto Const
Potion Property CampanaTreguaItem Auto Const
Spell Property CalmaTreguaSpell Auto Const
Message Property MsgBellCalm Auto Const
Message Property MsgBellCooldown Auto Const
Sound Property SoundBell Auto Const

Event OnEffectStart(Actor akTarget, Actor akCaster)
    Actor akPlayer = Game.GetPlayer()
    If akPlayer == None
        Return
    EndIf

    ; Objeto reutilizable: devolver siempre al inventario sin notificacion ruidosa
    If CampanaTreguaItem
        akPlayer.AddItem(CampanaTreguaItem, 1, True)
    EndIf

    If MainQuest == None
        Return
    EndIf

    Float fNow = Utility.GetCurrentRealTime()
    If (fNow - MainQuest.fLastBellTime) < 45.0
        If MsgBellCooldown
            MsgBellCooldown.Show()
        EndIf
        Return
    EndIf

    MainQuest.fLastBellTime = fNow
    If SoundBell
        SoundBell.Play(akPlayer)
    EndIf
    If MsgBellCalm
        MsgBellCalm.Show()
    EndIf

    ; Aplicar efecto pacificador temporal (20s) sin mutar Aggression permanente
    If CalmaTreguaSpell
        Int idx = 0
        While idx < 6
            Actor akNear = Game.FindRandomActorFromRef(akPlayer, 900.0)
            If akNear && akNear != akPlayer && akNear != MainQuest.SantaRef
                If akNear.IsInCombat()
                    akNear.StopCombat()
                    CalmaTreguaSpell.Cast(akNear, akNear)
                EndIf
            EndIf
            idx += 1
        EndWhile
    EndIf

    Int st = MainQuest.GetStage()
    If st >= 190 && st < 210 && MainQuest.SantaTruceMarker
        If akPlayer.GetDistance(MainQuest.SantaTruceMarker) < 1800.0
            MainQuest.SetStage(210)
        EndIf
    EndIf
EndEvent
