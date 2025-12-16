import unreal
import json
## Globals
project_dir = unreal.Paths.get_project_file_path()
tokens = project_dir.split('/')
productionArea = tokens[0]
artistName = ""

# Manage all variables via show.json
showJson = productionArea + '/show.json'
with open(showJson, 'r') as f:
    showData = f.read()
showVars = json.loads(showData)

def setCurrentLevel (seq, shot, dept):
    global showVars
    # First get the current World
    currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'

    LESubsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

    if not unreal.EditorAssetLibrary.does_asset_exist(assLvl):
        # Try to see if the sequence world level exists, if not, create it and set to it.
        unreal.LevelEditorSubsystem().new_level(assLvl)

    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/' + dept +'/' + shot + '_' + dept

    if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        print ('Level does not exist ' + lvlPath + ' - cannot set!')
        return (-1)
    else:
        LESubsystem.set_current_level_by_name(seq + '0000' + '_ASS')  # Set to the ASS level first
        LESubsystem.set_current_level_by_name(shot + '_' + dept)

    return (0)

def createAndSetLevel(seq, shot, dept):
    # First get the current World
    currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'

    LESubsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not unreal.EditorAssetLibrary.does_asset_exist(assLvl):
        # Try to see if the sequence world level exists, if not, create it and set to it.
        LESubsystem.new_level(assLvl)

    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/' + dept + '/' + shot + '_' + dept

    if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        LESubsystem.set_current_level_by_name(shot + '_ASS') # Set to the ASS level first
        LESubsystem.new_level(lvlPath) # this creates the level, but also sets it.. *sigh*, but the new function pops up a dialogue box.. *double sigh*
        LESubsystem.load_level(assLvl)
        LESubsystem.set_current_level_by_name(seq + '_ASS') # Set to the ASS level first
        # Add the level to the world and set to the level
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath, unreal.LevelStreamingAlwaysLoaded) # this sets the level as well.. woo hoo!
        unreal.EditorAssetLibrary().save_asset(assLvl, only_if_is_dirty=False) # save the ASS level after adding a new sublevel, otherwise, it doesn't take
    else: # level already exists, make it current
        LESubsystem.set_current_level_by_name(shot + '_ASS') # Set to the ASS level first
        LESubsystem.set_current_level_by_name(shot + '_' + dept)

    return (0)

def createAndSetEnvLevel(seq, shot, env):
    dept = 'env'
    # First get the current World
    currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'

    LESubsystem = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not unreal.EditorAssetLibrary.does_asset_exist(assLvl):
        # Try to see if the sequence world level exists, if not, create it and set to it.
        LESubsystem.new_level(assLvl)

    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/' + dept + '/' + env

    if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        LESubsystem.set_current_level_by_name(shot + '_ASS') # Set to the ASS level first
        LESubsystem.new_level(lvlPath) # this creates the level, but also sets it.. *sigh*, but the new function pops up a dialogue box.. *double sigh*
        LESubsystem.load_level(assLvl)
        LESubsystem.set_current_level_by_name(seq + '_ASS') # Set to the ASS level first
        # Add the level to the world and set to the level
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath, unreal.LevelStreamingAlwaysLoaded) # this sets the level as well.. woo hoo!
        unreal.EditorAssetLibrary().save_asset(assLvl, only_if_is_dirty=False) # save the ASS level after adding a new sublevel, otherwise, it doesn't take
    else: # level already exists, make it current
        LESubsystem.set_current_level_by_name(shot + '_ASS') # Set to the ASS level first
        LESubsystem.set_current_level_by_name(env)

    return (0)
def findRigPath (assetPath, assetName):

    rigDir = assetPath + '/rig/'

    #print(rigDir)
    rigVersions = unreal.EditorAssetLibrary.list_assets(rigDir, recursive=False, include_folder=True)
    #print(rigVersions)
    for idx in range(len(rigVersions)):  # Get current version from directory
        #print(rigVersions[idx])
        if unreal.EditorAssetLibrary.does_directory_exist(rigVersions[idx]):  # if this is a directory
            tmpToken = rigVersions[idx].split('/')[-2]
            if tmpToken.isnumeric() and len(tmpToken) == 3:  # this is a version dir
                rigVers = tmpToken
                break

    rigPath = rigDir + rigVers + '/ass/' + assetName # This follows the pipeline convention

    return (rigPath)

def findMdlPath (assetPath, assetName):

    mdlDir = assetPath + '/mdl/'

    #print(mdlDir)
    mdlVersions = unreal.EditorAssetLibrary.list_assets(mdlDir, recursive=False, include_folder=True)
    #print(mdlVersions)
    for idx in range(len(mdlVersions)):  # Get current version from directory
        #print(mdlVersions[idx])
        if unreal.EditorAssetLibrary.does_directory_exist(mdlVersions[idx]):  # if this is a directory
            tmpToken = mdlVersions[idx].split('/')[-2]
            if tmpToken.isnumeric() and len(tmpToken) == 3:  # this is a version dir
                mdlVers = tmpToken
                break

    mdlPath = mdlDir + '/' + mdlVers + '/ass/' + assetName # This follows the pipeline convention

    return (mdlPath)

# Old set level function from Furiosa - keep as reference
# def setAnimLevel(seq, shot):
#     # First set the current world path
#     zeroShot = 'p' + seq + '_0000'
#     assLvl = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + zeroShot + '/' + zeroShot + '_ASS'
#
#
#     # Set the active level to the layout level - unlock it first (find out how)
#     ''' # not going to try to find the level via the world, just go out to disk for now
#     levels = unreal.EditorLevelUtils().get_levels(currWorld)
#
#     layoutLevel = None
#     for lvl in levels:
#         lvlStr = str(lvl) # convert to string to parse
#         lvlName = lvlStr.split('/')[-1].split('.')[0]
#         if lvlName == 'Layout':
#             layoutLevel = lvl
#     '''
#     lvlPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/anm/' + shot + '_anm'
#
#     if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
#         unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
#         unreal.LevelEditorSubsystem().new_level(lvlPath)  # this creates the level, but also sets it.. *sigh*, but the new function pops up a dialogue box.. *double sigh*
#         unreal.LevelEditorSubsystem().load_level(assLvl)
#         unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
#         # Add the level to the world and set to the level
#         currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
#         unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
#                                                    unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
#     else:  # level already exists, make it current
#         unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
#         currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
#         # only add the level to the world if it's not already in it:
#         levels = unreal.EditorLevelUtils().get_levels(currWorld)
#         animLevel = None
#         for lvl in levels:
#             lvlStr = str(lvl)  # convert to string to parse
#             lvlName = lvlStr.split('/')[-1].split('.')[0]
#             if lvlName == shot + '_anm':
#                 animLevel = lvl
#         if animLevel == None:
#             unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
#                                                        unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
#         unreal.LevelEditorSubsystem().set_current_level_by_name(shot + '_anm')
#
#     return


def getBPComponentVersion(actorName):
    allActors = unreal.EditorActorSubsystem().get_all_level_actors()
    actorNames = []
    for actor in allActors:
        actorNames.append(actor.get_actor_label(create_if_none=False))

    bp_component = allActors[actorNames.index(actorName)].get_editor_property('root_component')
    bp_path = bp_component.get_editor_property('child_actor_class').get_path_name()
    tokens = bp_path.split('/')
    return tokens[-5]

    # childActors = allActors[actorNames.index(actorName)].get_all_child_actors()
def getBPVersion(bpPath):
    bp_asset = unreal.load_asset(bpPath)
    subsystem: unreal.SubobjectDataSubsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle: unreal.SubobjectDataHandle = subsystem.k2_gather_subobject_data_for_blueprint(bp_asset)
    objects = []

    # get components in blueprint
    for handle in root_data_handle:
        subobject = subsystem.k2_find_subobject_data_from_handle(handle)
        objects.append(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobject))

    # remove duplicates
    objects = list(dict.fromkeys(objects))

    bp = unreal.EditorAssetLibrary.load_blueprint_class(bpPath)
    # check if ChildActorComponent and set the child actor class parameter
    for object in objects:
        # We are just returning the first child actor
        if "ChildActorComponent" in str(object):
            targetAsset = str(object.get_editor_property('child_actor_class')).split()[1]
            tokens = targetAsset.split('/')
            ver = tokens[7]
            return(ver)

def setBPInBP(bp_asset, bpPath):
    subsystem: unreal.SubobjectDataSubsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle: unreal.SubobjectDataHandle = subsystem.k2_gather_subobject_data_for_blueprint(bp_asset)
    objects = []

    # get components in blueprint
    for handle in root_data_handle:
        subobject = subsystem.k2_find_subobject_data_from_handle(handle)
        objects.append(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobject))

    # remove duplicates
    objects = list(dict.fromkeys(objects))

    bp = unreal.EditorAssetLibrary.load_blueprint_class(bpPath)
    # check if ChildActorComponent and set the child actor class parameter
    for object in objects:
        # We are just returning the first child actor
        if "ChildActorComponent" in str(object):
            object.set_child_actor_class(bp)
            break
    return
def make_blueprint_assembly_reference(assetName, assetPath, packagePath):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.Actor)

    # make the blueprint
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    blueprint = asset_tools.create_asset(assetName, packagePath, None, factory)

    # get the root data handle
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle = subsystem.k2_gather_subobject_data_for_blueprint(blueprint)[0]

    # add the blueprint component (not sure about class)

    # add sub object
    sub_handle, fail_reason = subsystem.add_new_subobject(
        unreal.AddNewSubobjectParams(
            parent_handle=root_data_handle,
            new_class=unreal.ChildActorComponent,
            blueprint_context=blueprint))

    if not fail_reason.is_empty():
        raise Exception("ERROR from sub_object_subsystem.add_new_subobject: " + fail_reason)

    subsystem.attach_subobject(root_data_handle, sub_handle)

    # Set our bp in bp
    setBPInBP(blueprint, assetPath)

    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    unreal.EditorAssetLibrary.save_asset(packagePath + '/' + assetName, only_if_is_dirty=False)
    return blueprint

def findAllHiddenLevels(seq, shot, shotList):
    # TODO:// Need the manifest to include hidden environments

    seqKeys = list(shotList.keys())
    shotKeys = []

    if (seq in seqKeys):
        shotKeys = list(shotList[seq].keys())

    hiddenLevels = []

    for sh in shotKeys:
        if sh == shot:
            continue
        else:
            hiddenLevels.append(sh + '_lay')
            hiddenLevels.append(sh + '_lgt')
            hiddenLevels.append(sh + '_anm')
            hiddenLevels.append(sh + '_fx')
            hiddenLevels.append(sh + '_crd')
            hiddenLevels.append(sh + '_lmb')

    return hiddenLevels

def findAllVisLevels(shot, shotList):
    #TODO:// Need the manifest to include visible environments

    visLevels = []

    visLevels.append(shot + '_lay')
    visLevels.append(shot + '_lgt')
    visLevels.append(shot + '_anm')
    visLevels.append(shot + '_fx')
    visLevels.append(shot + '_crd')
    visLevels.append(shot + '_lmb')

    return visLevels
def loadSequencer(showName, shotArea, seq, shot, dept, animStart, animStop, shotList):
    # Function to create and load the sequencer
    frame_rate = unreal.FrameRate(numerator=24, denominator=1)
    # Create our sequencer and load the fbx.. fingers and toes crossed

    # Create the master sequencer if not already there
    package_path = '/Game/' + showName + '/' + shotArea + '/' + seq + '/'
    sequenceAsset = package_path + seq + '_SEQ'

    if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset( seq + '_SEQ', package_path,
                                                                           unreal.LevelSequence,
                                                                           unreal.LevelSequenceFactoryNew())
        sequence.set_display_rate(frame_rate)

    #TODO:// Create the Shot sequencer if not already there
    package_path = '/Game/' + showName + '/' + shotArea + '/' + seq + '/' + shot + '/'
    sequenceAsset = package_path + shot + '_SEQ'

    if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        shotSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_SEQ', package_path,
                                                                               unreal.LevelSequence,
                                                                               unreal.LevelSequenceFactoryNew())
        shotSequence.set_display_rate(frame_rate)
    else:
        shotSequence = unreal.load_asset(sequenceAsset)


    # Create a temporary sequence in the shot asset folder
    package_path = '/Game/' + showName + '/' + shotArea + '/' + seq + '/' + shot + '/' + dept + '/'
    sequenceAsset = package_path + shot + '_' + dept + '_SEQ'
    if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        deptSequence = unreal.load_asset(sequenceAsset)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(deptSequence)
    else:
        deptSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_' + dept + '_SEQ', package_path,
                                                                               unreal.LevelSequence,
                                                                               unreal.LevelSequenceFactoryNew())
        deptSequence.set_display_rate(frame_rate)

    # TODO:// Add this sequencer to the shot sequencer and add the shot sequencer to the master sequencer
    # Add in the dept subsequence if not already there
    allMasterTracks = shotSequence.get_master_tracks()
    deptSubsequenceTrack = None
    for track in allMasterTracks:
        if track.__class__ == unreal.MovieSceneSubTrack and track.get_display_name() == dept.upper(): # make the track names upper case for clarity
            deptSubsequenceTrack = track  # Track found, just set the new range
            sections = deptSubsequenceTrack.get_sections()
            section = sections[0] # assume there is only one section

    if deptSubsequenceTrack == None:  # no track found, add the track
        deptSubsequenceTrack = shotSequence.add_master_track(track_type=unreal.MovieSceneSubTrack)
        deptSubsequenceTrack.set_display_name(dept.upper())
        section = deptSubsequenceTrack.add_section()

    section.set_sequence(deptSequence)
    section.set_start_frame_bounded(True)
    section.set_end_frame_bounded(True)
    section.set_start_frame(animStart)
    section.set_end_frame(animStop)

    shotSequence.set_playback_start(animStart)
    shotSequence.set_playback_end(animStop)
    shotSequence.set_view_range_start(animStart / 24)
    shotSequence.set_view_range_end(animStop / 24)
    shotSequence.set_work_range_start(animStart / 24)
    shotSequence.set_work_range_end(animStop / 24)

    # Look for the visibility track and sections, then set all other shots to hidden
    allMasterTracks = shotSequence.get_master_tracks()
    visTrack = None
    for track in allMasterTracks:
        if track.__class__ == unreal.MovieSceneLevelVisibilityTrack:
            visTrack = track
            # Get existing sections and change start/end frame and visibility members
            sections = visTrack.get_sections()
            for section in sections:
                if section.get_visibility() == unreal.LevelVisibility.VISIBLE:
                    level_vis_visible_section = section
                elif section.get_visibility() == unreal.LevelVisibility.HIDDEN:
                    level_vis_hidden_section = section
            break

    # Add the visibility track, if not already there.
    if visTrack == None:
        visTrack = shotSequence.add_master_track(track_type=unreal.MovieSceneLevelVisibilityTrack)
        level_vis_visible_section = visTrack.add_section()
        level_vis_hidden_section = visTrack.add_section()

        level_vis_visible_section.set_start_frame_bounded(True)
        level_vis_visible_section.set_end_frame_bounded(True)
        level_vis_visible_section.set_start_frame(animStart)
        level_vis_visible_section.set_end_frame(animStop)
        level_vis_visible_section.set_visibility(unreal.LevelVisibility.VISIBLE)
        level_vis_visible_section.set_row_index(0)
        level_vis_hidden_section.set_start_frame_bounded(True)
        level_vis_hidden_section.set_end_frame_bounded(True)
        level_vis_hidden_section.set_start_frame(animStart)
        level_vis_hidden_section.set_end_frame(animStop)
        level_vis_hidden_section.set_visibility(unreal.LevelVisibility.HIDDEN)
        level_vis_hidden_section.set_row_index(1)

        # Set all other anm levels to be hidden.

        visLevels = findAllVisLevels(shot, shotList)
        level_vis_visible_section.set_level_names(visLevels)

        hiddenLevels = findAllHiddenLevels(seq, shot, shotList)
        level_vis_hidden_section.set_level_names(hiddenLevels)

    return deptSequence

