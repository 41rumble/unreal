import unreal

def ImagePlatesOn():
    imagePlates = getAllImagePlates()
    for plate in imagePlates:
        plate.set_actor_hidden_in_game(False)
    return

def ImagePlatesOff():
    imagePlates = getAllImagePlates()
    for plate in imagePlates:
        plate.set_actor_hidden_in_game(True)
    return

def getAllImagePlates():
    imagePlates = []
    allActors = unreal.EditorActorSubsystem().get_all_level_actors()
    for actor in allActors:
        if actor.__class__ == unreal.ImagePlate:
            imagePlates.append(actor)

    return imagePlates