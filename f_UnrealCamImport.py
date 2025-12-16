import unreal
import json, os, sys
from PySide6 import QtWidgets, QtGui, QtCore
import f_unrealUtils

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

sys.path.insert(1, productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['toolsArea'])

import pyqtcss

sys.path.insert(1, productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['toolsArea'] + '/unreal')

diskToType = {'chr': 'Character', 'prp': 'Prop', 'set': 'Set', 'env': 'Environment', 'vhl': 'Vehicle',
              'wep': 'Weapon', 'hdr': 'HDR', 'shd': 'Shader', 'veg': 'Vegetation'}
typeToDisk = {'Character': 'chr', 'Prop': 'prp', 'Set': 'set', 'Environment': 'env', 'Vehicle': 'vhl',
              'Weapon': 'wep', 'HDR': 'hdr', 'Shader': 'shd', 'Vegetation': 'veg'}
class AlignDelegate(QtWidgets.QStyledItemDelegate):
    def initStyleOption(self, option, index):
        super(AlignDelegate, self).initStyleOption(option, index)
        option.displayAlignment = QtCore.Qt.AlignCenter

def loadJsons():
    global users
    global typesAndCats
    global assetsByID
    global assetVersions
    global typesList
    global seqList
    global seqVersions
    global shotList
    global shotVersions

    usersJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/users.json'
    with open(usersJsonPath, 'r') as f:
        jsonString = f.read()
    users = json.loads(jsonString)

    typesAndCatsPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/assetTypesAndCategories.json'
    with open(typesAndCatsPath, 'r') as f:
        jsonString = f.read()
    typesAndCats = json.loads(jsonString)

    assetsByIDPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/assetsByID.json'
    with open(assetsByIDPath, 'r') as f:
        jsonString = f.read()
    assetsByID = json.loads(jsonString)

    # Load the show versions from SG cache:
    versionsJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/assetVersions.json'
    with open(versionsJsonPath, 'r') as f:
        jsonString = f.read()
    assetVersions = json.loads(jsonString)

    typesList = list(typesAndCats.keys())

    # Load the seq versions from SG cache:
    seqJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/sequences.json'
    with open(seqJsonPath, 'r') as f:
        jsonString = f.read()
    seqList = json.loads(jsonString)

    # Load the seqVersions versions from SG cache:
    seqVersionsJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/sequenceVersions.json'
    with open(seqVersionsJsonPath, 'r') as f:
        jsonString = f.read()
    seqVersions = json.loads(jsonString)

    # Load the shot versions from SG cache:
    shotJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/shots.json'
    with open(shotJsonPath, 'r') as f:
        jsonString = f.read()
    shotList = json.loads(jsonString)

    # Load the shotVersions versions from SG cache:
    shotVersionsJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars[
        'dataArea'] + '/shotVersions.json'
    with open(shotVersionsJsonPath, 'r') as f:
        jsonString = f.read()
    shotVersions = json.loads(jsonString)

    return
def setAnimLevel(seq, shot):
    # First set the current world path
    zeroShot = 'p' + seq + '_0000'
    assLvl = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + zeroShot + '/' + zeroShot + '_ASS'


    # Set the active level to the layout level - unlock it first (find out how)
    ''' # not going to try to find the level via the world, just go out to disk for now
    levels = unreal.EditorLevelUtils().get_levels(currWorld)

    layoutLevel = None
    for lvl in levels:
        lvlStr = str(lvl) # convert to string to parse
        lvlName = lvlStr.split('/')[-1].split('.')[0]
        if lvlName == 'Layout':
            layoutLevel = lvl
    '''
    lvlPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shot + '/anm/' + shot + '_anm'

    if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        unreal.LevelEditorSubsystem().new_level(lvlPath)  # this creates the level, but also sets it.. *sigh*, but the new function pops up a dialogue box.. *double sigh*
        unreal.LevelEditorSubsystem().load_level(assLvl)
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        # Add the level to the world and set to the level
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                   unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!

    else:  # level already exists, make it current
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        # only add the level to the world if it's not already in it:
        levels = unreal.EditorLevelUtils().get_levels(currWorld)
        CamLevel = None
        for lvl in levels:
            lvlStr = str(lvl)  # convert to string to parse
            lvlName = lvlStr.split('/')[-1].split('.')[0]
            if lvlName == shot + '_anm':
                CamLevel = lvl
        if CamLevel == None:
            unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                       unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
        unreal.LevelEditorSubsystem().set_current_level_by_name(shot+ '_anm')

    return

def createCamActor(seq, shot, camera_name):
    subSys = unreal.EditorActorSubsystem()

    allLvlActors = subSys.get_all_level_actors()
    camActorName = camera_name
    for actor in allLvlActors:
        if actor.get_actor_label() == camActorName:
            return actor

    newActor = unreal.EditorLevelLibrary().spawn_actor_from_class(unreal.CineCameraActor, [0, 0, 0], [0, 0, 0])
    newActor.set_actor_label(camActorName)

    return newActor

def doFBXImport(sourcePath, destPath, destName, skeletonPath, replaceExisting=True) :
    AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
    AssetImportTask = unreal.AssetImportTask()

    AssetImportTask.set_editor_property('automated', True)
    AssetImportTask.set_editor_property('destination_path', destPath)
    AssetImportTask.set_editor_property('destination_name', destName)
    AssetImportTask.set_editor_property('filename', sourcePath)
    AssetImportTask.set_editor_property('replace_existing', replaceExisting)
    AssetImportTask.set_editor_property('save', True)

    # Load the target skeleton
    skeleton = unreal.load_object(name=skeletonPath, outer=None)

    options = unreal.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type", False)
    options.set_editor_property("import_animations", True)
    options.set_editor_property("import_materials", False)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("import_mesh", False)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("skeleton", skeleton)
    options.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
    options.set_editor_property("create_physics_asset", False)

    # Animation import options
    options.anim_sequence_import_data.set_editor_property('import_translation', unreal.Vector(0.0, 0.0, 0.0))
    options.anim_sequence_import_data.set_editor_property('import_rotation', unreal.Rotator(0.0, 0.0, 0.0))
    options.anim_sequence_import_data.set_editor_property('import_uniform_scale', 1.0)
    options.anim_sequence_import_data.set_editor_property('convert_scene', True)
    options.anim_sequence_import_data.set_editor_property('animation_length', unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    options.anim_sequence_import_data.set_editor_property('remove_redundant_keys', False)

    AssetImportTask.set_editor_property('options', options)

    AssetTools.import_asset_tasks([AssetImportTask])

def loadSequencer(seq, shot, vers, camHeadActor, camFBX, camName, createCutTrack):
    global shotList

    #camName = camFBX.split('.')[0]
    seqKeys = list(shotList.keys())
    shotKeys = []

    if (seq in seqKeys):
        shotKeys = list(shotList[seq].keys())

    if shot in shotKeys:
        animStart = shotList[seq][shot]['head_in']
        animStop = shotList[seq][shot]['tail_out'] + 1
        cutIn = shotList[seq][shot]['cut_in']
        cutOut = shotList[seq][shot]['cut_out']

    frame_rate = unreal.FrameRate(numerator=24, denominator=1)

    world = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object

    # Create our sequencer and load each fbx.. fingers and toes crossed

    # Create a temporary sequence in the shot asset folder
    package_path = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shot
    camFolder = None
    sequenceAsset = package_path + '/' + shot + '_SEQ'
    if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        sequence = unreal.load_asset(sequenceAsset)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(sequence)
        folders = sequence.get_root_folders_in_sequence()
        foundFolder = False
        for folder in folders:  # Find the camera folder
            if folder.get_folder_name() == 'Cam':
                camFolder = folder
                foundFolder = True
                break
        if not foundFolder:
            # add a layout folder
            camFolder = sequence.add_root_folder_to_sequence('Cam')
            camFolder.set_folder_color(unreal.Color(b=255, g=138, r=44, a=255))
    else:
        sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_SEQ', package_path,
                                                                           unreal.LevelSequence,
                                                                           unreal.LevelSequenceFactoryNew())
        sequence.set_display_rate(frame_rate)

        # add an Cam folder
        camFolder = sequence.add_root_folder_to_sequence('Cam')
        camFolder.set_folder_color(unreal.Color(b=255, g=138, r=44, a=255))

    # Set to SG range
    sequence.set_playback_start(animStart)
    sequence.set_playback_end(animStop)
    sequence.set_view_range_start(animStart/24)
    sequence.set_view_range_end(animStop/24)
    sequence.set_work_range_start(animStart/24)
    sequence.set_work_range_end(animStop/24)

    # Add all the actors to that sequence

    # Remove existing shot cam binding
    allBindings = sequence.get_bindings()
    idx = 0
    for idx in range(len(allBindings)):
        if allBindings[idx].get_display_name() == camName:
            if idx < len(allBindings) - 1 and allBindings[idx+1].get_display_name() == 'CameraComponent':
                allBindings[idx + 1].remove()
            allBindings[idx].remove()

    # Add back the binding
    camBinding = sequence.add_possessable(camHeadActor) # Don't put in any components yet
    camFolder.add_child_object_binding(camBinding)

    if camFBX != None:
        camera_component_binding = sequence.add_possessable(camHeadActor.get_cine_camera_component())
        camera_component_binding.set_parent(camBinding)
        camHeadFBXPath = productionArea + '/'+ showVars['showName']  + '/pub/'+ showVars['shotArea']  + '/' + seq + '/' + shot + '/cam/' + vers + '/' + camFBX

        # Add a focal length track and default it to 60
        focal_length_track = camera_component_binding.add_track(unreal.MovieSceneFloatTrack)
        focal_length_track.set_property_name_and_path('CurrentFocalLength', 'CurrentFocalLength')
        focal_length_section = focal_length_track.add_section()
        focal_length_section.set_start_frame_bounded(True)
        focal_length_section.set_end_frame_bounded(True)
        focal_length_section.set_start_frame(animStart)
        focal_length_section.set_end_frame(animStop)
        #for channel in focal_length_section.find_channels_by_type(unreal.MovieSceneScriptingFloatChannel):
        for channel in focal_length_section.get_all_channels():
            channel.set_default(60.0)

        # Add aperture track and default it to 2.8
        aperture_track = camera_component_binding.add_track(unreal.MovieSceneFloatTrack)
        aperture_track.set_property_name_and_path('Current Aperture', 'CurrentAperture')
        aperture_track_section = aperture_track.add_section()
        aperture_track_section.set_start_frame_bounded(True)
        aperture_track_section.set_end_frame_bounded(True)
        aperture_track_section.set_start_frame(animStart)
        aperture_track_section.set_end_frame(animStop)
        #for channel in aperture_track_section.find_channels_by_type(unreal.MovieSceneScriptingFloatChannel):
        for channel in aperture_track_section.get_all_channels():
            channel.set_default(2.8)

        # Add manual focus distance and default it to 500.0
        focus_track = camera_component_binding.add_track(unreal.MovieSceneFloatTrack)
        focus_track.set_property_name_and_path('Manual Focus Distance', 'FocusSettings.ManualFocusDistance')
        focus_track_section = focus_track.add_section()
        focus_track_section.set_start_frame_bounded(True)
        focus_track_section.set_end_frame_bounded(True)
        focus_track_section.set_start_frame(animStart)
        focus_track_section.set_end_frame(animStop)
        #for channel in focus_track_section.find_channels_by_type(unreal.MovieSceneScriptingFloatChannel):
        for channel in focus_track_section.get_all_channels():
            channel.set_default(500.0)

        # Set Options for fbx import
        import_options = unreal.MovieSceneUserImportFBXSettings()
        import_options.set_editor_property("create_cameras", False)
        import_options.set_editor_property("reduce_keys", False)
        import_options.set_editor_property("match_by_name_only", False)
        import_options.set_editor_property("replace_transform_track", True)
        import_options.set_editor_property("force_front_x_axis", False)

        #print("DEBUG!!!!")
        #print("Importing:   " + camHeadFBXPath)
        unreal.SequencerTools.import_level_sequence_fbx(world, sequence, [camBinding, camera_component_binding], import_options, camHeadFBXPath)

    if createCutTrack:
        allMasterTracks = sequence.get_master_tracks()

        camera_id = sequence.get_binding_id(camBinding)
        camera_cut_track = None

        for track in allMasterTracks:
            if track.get_display_name() == 'Camera Cuts':
                camera_cut_track = track
                break

        if camera_cut_track == None:
            camera_cut_track = sequence.add_master_track(unreal.MovieSceneCameraCutTrack)
            camera_cut_track.set_display_name('Camera Cuts')

        sections = camera_cut_track.get_sections()
        if len(sections) == 0:
            camera_section = camera_cut_track.add_section()
            camera_section.set_range(animStart, animStop)
            camera_section.set_camera_binding_id(camera_id)
        else:
           camera_section = sections[0]
           camera_section.set_range(animStart, animStop)
           if camName.endswith('_000'): # only set the first cam in the shot until we have edl integeration
            camera_section.set_camera_binding_id(camera_id)

    # Refresh to visually see the new tracks and sections added
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

    # save the master sequencer
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=False)

    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

    return sequence

def createCutObjects(seq, shotName, camHeadActor, camName, frame_rate, animStart, animStop, mSeq, row):
    # Create camera sequencer
    package_path = '/Game/' + showVars['showName'] + '/' + showVars[
        'shotArea'] + '/' + seq + '/' + shotName
    sequenceAsset = package_path + '/' + camName
    if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(camName, package_path,
                                                                           unreal.LevelSequence,
                                                                           unreal.LevelSequenceFactoryNew())

        # Set to SG range
        sequence.set_display_rate(frame_rate)
        sequence.set_playback_start(animStart)
        sequence.set_playback_end(animStop)
        sequence.set_view_range_start(animStart / 24)
        sequence.set_view_range_end(animStop / 24)
        sequence.set_work_range_start(animStart / 24)
        sequence.set_work_range_end(animStop / 24)

        camBinding = sequence.add_possessable(camHeadActor)
        # Reference in the master sequence
        masterTrack = sequence.add_master_track(track_type=unreal.MovieSceneSubTrack)
        masterTrack.set_display_name(shotName + '_SEQ')
        section = masterTrack.add_section()
        section.set_sequence(mSeq)
        section.set_start_frame_bounded(True)
        section.set_end_frame_bounded(True)
        section.set_start_frame(animStart)
        section.set_end_frame(animStop)

        camera_cut_track = sequence.add_master_track(unreal.MovieSceneCameraCutTrack)
        camera_cut_track.set_display_name('Camera Cuts')
        camera_section = camera_cut_track.add_section()
        camera_section.set_range(animStart, animStop)
        camera_id = sequence.get_binding_id(camBinding)
        camera_section.set_camera_binding_id(camera_id)

        # Lock this cut track's viewport - not needed
        # unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(sequence)
        # unreal.LevelSequenceEditorBlueprintLibrary.select_tracks([camera_cut_track])
        # unreal.LevelSequenceEditorBlueprintLibrary.set_lock_camera_cut_to_viewport(True)

        unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=False)
    else:
        sequence = unreal.load_asset(sequenceAsset)

    # Create the camera cut sequencer if not there
    cutAsset = package_path + '/' + shotName + '_CUT'
    if not unreal.EditorAssetLibrary.does_asset_exist(cutAsset):
        cutSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shotName + '_CUT',
                                                                              package_path,
                                                                              unreal.LevelSequence,
                                                                              unreal.LevelSequenceFactoryNew())

        # Set to SG range
        cutSequence.set_display_rate(frame_rate)
        cutSequence.set_playback_start(animStart)
        cutSequence.set_playback_end(animStop)
        cutSequence.set_view_range_start(animStart / 24)
        cutSequence.set_view_range_end(animStop / 24)
        cutSequence.set_work_range_start(animStart / 24)
        cutSequence.set_work_range_end(animStop / 24)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(cutSequence)
    else:
        cutSequence = unreal.load_asset(cutAsset)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(cutSequence)

    # TODO:// Need to figure out how to to this right - Add shot to track
    # Currently new tracks don't show, but are there until you drag it down in the GUI. AK!
    allMasterTracks = cutSequence.get_master_tracks()

    shotTrack = None
    for track in allMasterTracks:
        if track.get_display_name() == shotName + '_CUT':
            shotTrack = track
            break

    if shotTrack == None:
        shotTrack = cutSequence.add_track(track_type=unreal.MovieSceneCinematicShotTrack)
        shotTrack.set_display_name(shotName + '_CUT')
        #shotTrack.set_display_name(camName)
    sections = shotTrack.get_sections()
    found = False
    for s in sections:
        if str(s.get_shot_display_name()) == camName:
            found = True
            break
    if not found:
        section = shotTrack.add_section()
        section.set_sequence(sequence)
        section.set_start_frame_bounded(True)
        section.set_end_frame_bounded(True)
        section.set_shot_display_name(camName)
        section.set_row_index(row)
        shotTrack.set_track_row_display_name(camName, row)
        # section.set_start_frame(animStart + row * 10)
        # section.set_end_frame(animStop + row * 10)

    # Refresh to visually see the new tracks and sections added
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
    unreal.EditorAssetLibrary().save_asset(cutAsset, only_if_is_dirty=False)
    #unreal.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    #unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(cutSequence)

    return shotTrack
def doCamImport():
    global seqComboBox
    global versComboBox
    global midWindow
    global bottomWindow
    global shotList

    seq = seqComboBox.currentText()
    errTxt = ''
    frame_rate = unreal.FrameRate(numerator=24, denominator=1) # get from show json eventually
    shotKeys = []
    seqKeys = list(shotList.keys())
    if (seq in seqKeys):
        shotKeys = list(shotList[seq].keys())

    subSys = unreal.EditorActorSubsystem()
    allLvlActors = subSys.get_all_level_actors()

    # Get all seq cams
    seqCams = []
    seqCamNames = []
    for actor in allLvlActors:
        actorName = actor.get_actor_label(create_if_none=False)
        if str(actorName).startswith(seq + '_seqCam'):
            seqCams.append(actor)
            seqCamNames.append(actorName)

    # Okay, for each shot that's checked, let's import/update the camera
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 5)
        if checkBox.isChecked():
            shotName = midWindow.item(row,0).text()
            #vers = getPublishedAnimVersion(seq, shotName)
            dropDown = midWindow.cellWidget(row, 1)
            vers = dropDown.currentText()

            if shotName in shotKeys:
                animStart = shotList[seq][shotName]['head_in']
                animStop = shotList[seq][shotName]['tail_out'] + 1

            # Loop through cam publish directory and import each camera
            pubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shotName + '/cam/' + vers
            if not os.path.exists(pubPath):
                errTxt != 'Cannot find published cameras for shot ' + shotName + ' in ' + pubPath
                #continue

            numShotTrackRows = 0
            if os.path.exists(pubPath):
                camContents = os.listdir(pubPath)

                # pubCams(shot cams from maya)- and likely cam counts
                pubCams = []
                for cam in camContents:
                    if not cam.endswith ('.fbx'): # only look at the fbx exports
                        continue
                    pubCams.append(cam)

                # Handle maya cams
                # Set back to the anm level
                f_unrealUtils.setCurrentLevel(seq, shotName, 'anm')
                for cam in pubCams:
                    tokens = cam.split('.')
                    camName = tokens[0]
                    # Create the cam actor, if not already there
                    camHeadActor = createCamActor(seq, shotName, camName)
                    camHeadActor.set_folder_path(shotName + '_cam')

                    # import/reimport the cam fbx
                    # load the right sequencer and import/update the tracks with the fbx
                    if len(pubCams) == 1 and len(seqCams) == 0: # We want to create the camera cut track in the sequencer
                        mSeq = loadSequencer(seq, shotName, vers, camHeadActor, cam, camName, True)
                    elif len(pubCams) > 1 or len(seqCams) > 0:
                        mSeq = loadSequencer(seq, shotName, vers, camHeadActor, cam, camName, False) # if we have seqcams or there are more than 1 cam in this shot, create the CUT logic
                        createCutObjects(seq, shotName, camHeadActor, camName, frame_rate, animStart, animStop, mSeq, numShotTrackRows)
                        numShotTrackRows += 1

            # Handle seq cams
            # Set to the ass level
            unreal.LevelEditorSubsystem().set_current_level_by_name(seq + '_ASS')
            for seqIdx in range(len(seqCams)):
                camHeadActor = seqCams[seqIdx]
                camName = seqCamNames[seqIdx]
                mSeq = loadSequencer(seq, shotName, vers, seqCams[seqIdx], None, camName, False)
                createCutObjects(seq, shotName, camHeadActor, camName, frame_rate, animStart, animStop, mSeq, numShotTrackRows)
                numShotTrackRows += 1

            # Drop down an cam version folder in the cam diretory - lol forgot to do this
            verDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/cam/' + vers
            asset_util = unreal.EditorAssetLibrary()
            currentVersion = findCurVersion(seq, shotName)
            # Need to find old version dir
            if currentVersion != None and currentVersion != vers:
                curDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/cam/' + currentVersion
                if asset_util.does_directory_exist(curDir):
                    asset_util.delete_directory(curDir)

            # create the new version directory
            if not asset_util.does_directory_exist(verDir):
                asset_util.make_directory(verDir)

            # Need to save all levels in between new level creation
            #currWorld = unreal.EditorLevelLibrary.get_editor_world()
            #lvlPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/anm/' + shotName + '_anm'
            unreal.EditorLoadingAndSavingUtils.save_current_level()
            #zeroShot = 'p' + seq + '_0000'
            #assLvl = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + zeroShot + '/' + zeroShot + '_ASS'
            unreal.LevelEditorSubsystem().set_current_level_by_name(seq + '_ASS')
            unreal.EditorLoadingAndSavingUtils.save_current_level()

    bottomWindow.clear()
    if errTxt != '':
        bottomWindow.setText(errTxt)

    fillMidWindow()

    return

def findCurVersion (seq, shotName):
    verDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/cam/'

    uAssets = unreal.EditorAssetLibrary.list_assets(verDir, recursive=False, include_folder=True)
    uAssets.sort()
    idx = 0
    currentVersion = None
    for idx in range(len(uAssets)):
        if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
            currentVersion = uAssets[idx].split('/')[-2]

    return currentVersion

def findCurPlateVersion (seq, shotName):
    verDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/'

    uAssets = unreal.EditorAssetLibrary.list_assets(verDir, recursive=False, include_folder=True)
    uAssets.sort()
    idx = 0
    currentVersion = None
    for idx in range(len(uAssets)):
        if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
            currentVersion = uAssets[idx].split('/')[-2]

    return currentVersion

def selectAll():
    global midWindow
    global allSelected

    numRows = midWindow.rowCount()
    allSelected = not allSelected

    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 5)
        checkBox.setChecked(allSelected)
    return

def fillMidWindow():
    global midWindow
    global shotList
    global seqComboBox
    global bottomWindow

    midWindow.clear()
    seq = seqComboBox.currentText()

    midWindow.setColumnCount(6)
    midWindow.setHorizontalHeaderLabels(['Shot', 'Pub Cam Ver', 'Curr Cam Ver', 'Pub Plate Ver', 'Curr Plate Ver', 'Update'])

    shotKeys = list(shotList.keys())

    # Get our sequence from the working dir
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    workingSeq = tokens[4]
    errTxt = ''

    if seq != workingSeq:
        errTxt += 'Warning, selected sequence does not match working sequence!\n'

    if seq in shotKeys:
        shots = list(shotList[seq].keys())
        midWindow.setRowCount(len(shots))
        shots.sort()
        rowCount = 0
        for shot in shots:
            # Get the max published version
            pubVersions = getPublishedCamVersion(seq, shot)
            # Get the current version
            curVersion = getCurrentCamVersion(seq, shot)

            dropDown = QtWidgets.QComboBox(parent=midWindow)
            dropDown.addItems(pubVersions)

            midWindow.setItem(rowCount, 0, QtWidgets.QTableWidgetItem(shot))
            midWindow.setCellWidget(rowCount, 1, dropDown)
            midWindow.setItem(rowCount, 2, QtWidgets.QTableWidgetItem(curVersion))

            # Get the max published version
            pubVersions = getPublishedPlateVersion(seq, shot)
            dropDown = QtWidgets.QComboBox(parent=midWindow)
            dropDown.addItems(pubVersions)

            # Get the current version
            curVersion = getCurrentPlateVersion(seq, shot)
            midWindow.setCellWidget(rowCount, 3, dropDown)
            midWindow.setItem(rowCount, 4, QtWidgets.QTableWidgetItem(curVersion))
            checkBox = QtWidgets.QCheckBox(parent=midWindow)
            checkBox.setStyleSheet("text-align: center; margin-left:50%; margin-right:50%;")
            midWindow.setCellWidget(rowCount, 5, checkBox)

            rowCount += 1

    header = midWindow.horizontalHeader()
    header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeToContents)
    midWindow.resizeColumnToContents(5)

    bottomWindow.clear()
    if errTxt != '':
        bottomWindow.setText(errTxt)
    return

def getCurrentCamVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/'+ showVars['showName']  + '/prd/'+ showVars['shotArea']  + '/' + seq + '/unreal/Content/'+ showVars['showName']  + '/shots/' + seq + '/' + shot + '/cam/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver) and ver.isnumeric():
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def getPublishedCamVersion(seq, shot):
    maxVersion = ['None'] # a list of versions
    pubPath = productionArea + '/'+ showVars['showName']  + '/pub/'+ showVars['shotArea']  + '/' + seq + '/' + shot + '/cam/'
    if os.path.exists(pubPath):
        versions = os.listdir(pubPath)
        versions.remove('bakes')
        if os.path.exists(pubPath + '/000.lnk'):
            versions.remove('000.lnk')  # remove version 000
        versions.sort(reverse=True)
        if len(versions) > 0:
            maxVersion = versions

    return maxVersion

def getCurrentPlateVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/'+ showVars['showName']  + '/prd/'+ showVars['shotArea']  + '/' + seq + '/unreal/Content/'+ showVars['showName']  + '/shots/' + seq + '/' + shot + '/imagePlane/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver) and ver.isnumeric():
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def getPublishedPlateVersion(seq, shot):
    maxVersion = ['None']
    pubPath = productionArea + '/'+ showVars['showName']  + '/pub/'+ showVars['shotArea']  + '/' + seq + '/' + shot + '/imagePlane/'
    if os.path.exists(pubPath):
        versions = os.listdir(pubPath)
        #versions.remove('bakes')
        if os.path.exists(pubPath + '/000.lnk'):
            versions.remove('000.lnk')  # remove version 000
        versions.sort(reverse=True)
        if len(versions) > 0:
            maxVersion = versions

    return maxVersion

def doPlateImport():
    global seqComboBox
    global shotList

    # Get asset tools
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    seq = seqComboBox.currentText()

    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 5)
        if checkBox.isChecked():
            shotName = midWindow.item(row, 0).text()
            dropDown = midWindow.cellWidget(row, 3)
            vers = dropDown.currentText()
            animStart = shotList[seq][shotName]['head_in']
            animStop = shotList[seq][shotName]['tail_out']

            f_unrealUtils.setCurrentLevel(seq, shotName, 'anm')
            allActors = unreal.EditorActorSubsystem().get_all_level_actors()

            cameraActor = None
            camName = shotName + '_000' # assume that the plate is attached to the first camera in the shot
            # find the camera actor
            for actor in allActors:
                actorName = actor.get_actor_label(create_if_none=False)
                if str(actorName) == camName:
                    cameraActor = actor
                    break
            if cameraActor == None:
                print ("Camera not found for shot: " + shotName + "  - not importing plate")
                continue

            # Create image plate file sequence asset - img src node - can reference external textures
            imgMediaSrcPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/'

            # Create Image plane dir, if not there
            if not unreal.EditorAssetLibrary().does_directory_exist(imgMediaSrcPath):
                unreal.EditorAssetLibrary().make_directory(imgMediaSrcPath)

            imgMediaSrcName = shotName + '_plate_src'
            if unreal.EditorAssetLibrary.does_asset_exist(imgMediaSrcPath + imgMediaSrcName):
                imgMediaSrcObj = unreal.EditorAssetLibrary.load_asset(imgMediaSrcPath + imgMediaSrcName)
                if imgMediaSrcObj.__class__ == unreal.ImgMediaSource: # Old image pipeline, delete
                    unreal.EditorAssetLibrary.delete_asset(imgMediaSrcPath + imgMediaSrcName)
                    imgMediaSrcObj = unreal.AssetTools.create_asset(asset_tools, asset_name=imgMediaSrcName,
                                                                    package_path=imgMediaSrcPath,
                                                                    asset_class=unreal.FileMediaSource,
                                                                    factory=unreal.FileMediaSourceFactoryNew())
            else:
                imgMediaSrcObj = unreal.AssetTools.create_asset(asset_tools, asset_name=imgMediaSrcName,
                                                                package_path=imgMediaSrcPath, asset_class=unreal.FileMediaSource,
                                                                factory=unreal.FileMediaSourceFactoryNew())

            frameRate = unreal.FrameRate(numerator=24, denominator=1)
            #imgMediaSrcObj.set_editor_property('frame_rate_override', frameRate)
            platePath = productionArea + '/'+ showVars['showName']  + '/pub/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/' + str(vers) + '/' + shotName + '_imagePlane.mov'
            if os.path.exists(platePath): # only set the path if it exists
                imgMediaSrcObj.set_editor_property('file_path', platePath)

            unreal.EditorAssetLibrary.save_asset(imgMediaSrcPath + imgMediaSrcName)

            # Create media player asset
            MPPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/'
            MPName = shotName + '_plate_MP'
            if unreal.EditorAssetLibrary.does_asset_exist(MPPath + MPName):
                MPObj = unreal.EditorAssetLibrary.load_asset(MPPath + MPName)
            else:
                MPObj = unreal.AssetTools.create_asset(asset_tools, asset_name=MPName,
                                                        package_path=MPPath,
                                                        asset_class=unreal.MediaPlayer,
                                                        factory=unreal.MediaPlayerFactoryNew())

            unreal.EditorAssetLibrary.save_asset(MPPath + MPName)


            # Create media texture asset
            texPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/'
            texName = shotName + '_plate_tex'
            if unreal.EditorAssetLibrary.does_asset_exist(texPath + texName):
                texObj = unreal.EditorAssetLibrary.load_asset(texPath + texName)
            else:
                texObj = unreal.AssetTools.create_asset(asset_tools, asset_name=texName,
                                                        package_path=texPath,
                                                        asset_class=unreal.MediaTexture,
                                                        factory=unreal.MediaTextureFactoryNew())

            texObj.set_editor_property('media_player', MPObj)
            unreal.EditorAssetLibrary.save_asset(texPath + texName)

            # Create material instance asset
            matPath = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/'
            matName = shotName + '_plate_mat'
            if unreal.EditorAssetLibrary.does_asset_exist(matPath + matName):
                matObj = unreal.EditorAssetLibrary.load_asset(matPath + matName)
            else:
                matObj = unreal.AssetTools.create_asset(asset_tools, asset_name=matName,
                                                        package_path=matPath,
                                                        asset_class=unreal.MaterialInstanceConstant,
                                                        factory=unreal.MaterialInstanceConstantFactoryNew())
            materialParent = unreal.EditorAssetLibrary.load_asset(
                '/Game/'+ showVars['showName']  + '/kmmShotContent/imagePlane/M_imagePlane_master')
            matObj.set_editor_property('parent', materialParent)

            unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(matObj, 'InputTexture', texObj)
            unreal.EditorAssetLibrary.save_asset(matPath + matName)

            # Create image plate actor
            plateActorName = shotName + '_plate'
            plateActor = None

            for actor in allActors:
                actorName = actor.get_actor_label(create_if_none=False)
                if str(actorName) == plateActorName:
                    plateActor = actor
                    break

            if plateActor == None: # Create the plate actor if it wasn't found
                plateActor = unreal.EditorLevelLibrary().spawn_actor_from_class(unreal.ImagePlate, [0, 0, 0], [0, 0, 0])
                plateActor.set_actor_label(plateActorName)

            plateActor.image_plate.set_material(0, matObj) # set the material
            # attach the plate to the camera
            plateActor.attach_to_actor(parent_actor=cameraActor, socket_name='None',
                                     location_rule=unreal.AttachmentRule.SNAP_TO_TARGET,
                                     rotation_rule=unreal.AttachmentRule.SNAP_TO_TARGET,
                                     scale_rule=unreal.AttachmentRule.SNAP_TO_TARGET, weld_simulated_bodies=False)

            # In the sequencer, create or set to the unreal.MovieSceneMediaTrack master track
            package_path = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName
            camFolder = None
            sequenceAsset = package_path + '/' + shotName + '_SEQ'

            if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
                # print(sequenceAsset)
                sequence = unreal.load_asset(sequenceAsset)
                unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(sequence)
                folders = sequence.get_root_folders_in_sequence()
                foundFolder = False
                for folder in folders:  # Find the layout folder
                    if folder.get_folder_name() == 'Cam':
                        camFolder = folder
                        foundFolder = True
                        break
            else:
                print ("No shot sequencer found for: " + shotName)

            allMasterTracks = sequence.get_master_tracks()
            # Find out what kind of track the image src track is and add it or set to it
            mediaTrack = None
            for track in allMasterTracks:
                if track.__class__ == unreal.MovieSceneMediaTrack:
                    mediaTrack = track

            if mediaTrack == None:
                mediaTrack = sequence.add_master_track(track_type=unreal.MovieSceneMediaTrack)
                mediaTrack.set_display_name('image plane')
                #mediaTrack.set_editor_property('display_name', 'image plane')

            # Add the plate into the sequencer if not already there
            actorBinding = sequence.find_binding_by_name(plateActorName)
            tracks = actorBinding.get_tracks()
            trans_track = None
            for track in tracks:
                if str(track.get_display_name()) == 'Transform':
                    trans_track = track

            # Finding existing tracks and section
            if (len(tracks) == 0):  # Only create the track if it's not already there
                actorBinding = sequence.add_possessable(plateActor)
                camFolder.add_child_object_binding(actorBinding)

            if trans_track == None:
                trans_track = actorBinding.add_track(unreal.MovieScene3DTransformTrack)

            sections = trans_track.get_sections()
            if len(sections) > 0:
                section = sections[0] # don't change what's it the section if it's already there
            else:
                section = trans_track.add_section()
                allChannels = section.get_all_channels()
                allChannels[0].set_default(100.0)  # set the plate back by 1m by default
                section.set_start_frame_bounded(True)
                section.set_end_frame_bounded(True)
                section.set_start_frame(animStart)
                section.set_end_frame(animStop)

            # Get existing sections and change start/end frame and visibility members
            # Then set the unreal.MovieSceneMediaPlayerPropertyTrack for the material to texture

            sections = mediaTrack.get_sections()
            if len(sections) > 0:
               section = sections[0]
            else:
                section = mediaTrack.add_section()
                section.set_start_frame_bounded(True)
                section.set_end_frame_bounded(True)
                section.set_start_frame(animStart)
                section.set_end_frame(animStop)
                section.set_editor_property('media_source', imgMediaSrcObj)
                section.set_editor_property('media_texture', texObj)

            # Refresh to visually see the new tracks and sections added
            unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

            # save the master sequencer
            unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=False)
            unreal.EditorLoadingAndSavingUtils.save_current_level()

            # Create the version folder - deleting any old ones
            verDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/' + str(vers)
            asset_util = unreal.EditorAssetLibrary()
            currentVersion = findCurPlateVersion(seq, shotName)
            # Need to find old version dir
            if currentVersion != None and currentVersion != vers:
                curDir = '/Game/'+ showVars['showName']  + '/'+ showVars['shotArea']  + '/' + seq + '/' + shotName + '/imagePlane/' + currentVersion
                if asset_util.does_directory_exist(curDir):
                    asset_util.delete_directory(curDir)

            # create the new version directory
            if not asset_util.does_directory_exist(verDir):
                asset_util.make_directory(verDir)

    return

def newSeqCam():
    global seqComboBox
    global versComboBox
    global midWindow
    global bottomWindow
    global shotList

    # Add new sequencer based cameras and add to each shot's sequencer
    # BUT DO NOT add a transform track, so they can all share the same transform - until you want to override

    seq = seqComboBox.currentText()
    errTxt = ''
    frame_rate = unreal.FrameRate(numerator=24, denominator=1)  # get from show json eventually
    shotKeys = []
    seqKeys = list(shotList.keys())
    if (seq in seqKeys):
        shotKeys = list(shotList[seq].keys())

    subSys = unreal.EditorActorSubsystem()
    allLvlActors = subSys.get_all_level_actors()

    # Get all seq cams
    seqCams = []
    seqCamNames = []
    for actor in allLvlActors:
        actorName = actor.get_actor_label(create_if_none=False)
        if str(actorName).startswith(seq + '_seqCam'):
            seqCams.append(actor)
            seqCamNames.append(actorName)

    if len(seqCamNames) > 0:
        seqCamNames.sort()
        latestVers = int(seqCamNames[-1].split('_')[-1])
        # Set to the ass level
        unreal.LevelEditorSubsystem().set_current_level_by_name(seq + '_ASS')
        seqCamActor = createCamActor(seq, seq + '_0000', seq + '_seqCam_' + str(latestVers+1).zfill(3)) # seq and shot name doesn't matter
    else:
        unreal.LevelEditorSubsystem().set_current_level_by_name(seq + '_ASS')
        seqCamActor = createCamActor(seq, seq + '_0000', seq + '_seqCam_000')  # seq and shot name doesn't matter

    seqCamActor.set_folder_path('SEQ_cam')
    return

def setupGUI():
    global seqList
    global shotList
    global seqComboBox
    global mainWindow
    global midWindow
    global bottomWindow
    global allSelected

    allSelected = False

    # Have to put these 3 lines in front of any PySide2 GUI code so it hooks into the Unreal event loop
    # otherwise UE5 will crash
    app = None
    if not QtWidgets.QApplication.instance():
        app = QtWidgets.QApplication(sys.argv)

    # Main
    fixedFont = QtGui.QFont()
    fixedFont.setFamily('Courier')
    fixedFont.setFixedPitch(True)
    fixedFont.setStyleHint(QtGui.QFont.Monospace)

    mainWindow = QtWidgets.QWidget()
    mainWindow.setFont(fixedFont)
    mainLayout = QtWidgets.QVBoxLayout()
    mainWindow.setWindowTitle('Fathom Unreal Camera Importer')
    mainWindow.setMinimumSize(1024, 480)

    #style_string = pyqtcss.get_style("dark_blue")
    #mainWindow.setStyleSheet(style_string)

    # Top
    topWindow = QtWidgets.QWidget(parent=mainWindow)
    topLayout = QtWidgets.QHBoxLayout()
    selectAllButton = QtWidgets.QPushButton('Select All', parent=mainWindow)
    selectAllButton.clicked.connect(selectAll)
    seqComboBox = QtWidgets.QComboBox(parent=topWindow)
    seqComboBox.addItems(list(seqList.keys()))

    # Mid
    #midWindow = QtWidgets.QListWidget(parent=mainWindow)
    #midWindow.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
    midWindow = QtWidgets.QTableWidget(parent=mainWindow)
    midWindow.verticalHeader().setVisible(False)
    delegate = AlignDelegate(midWindow)
    midWindow.setItemDelegate(delegate)
    midWindow.setEditTriggers(QtWidgets.QTableWidget.NoEditTriggers)

    # Get our sequence from the working dir
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    sl = list(seqList.keys())
    seqComboBox.setCurrentIndex(sl.index(tokens[4]))

    seqComboBox.currentIndexChanged.connect(fillMidWindow)

    importCamButton = QtWidgets.QPushButton('Import/Update Cam', parent=topWindow)
    importCamButton.clicked.connect(doCamImport)

    importPlateButton = QtWidgets.QPushButton('Import/Update Plate', parent=topWindow)
    importPlateButton.clicked.connect(doPlateImport)

    topLayout.addWidget(seqComboBox)
    topLayout.addWidget(selectAllButton)
    topLayout.addWidget(importCamButton)
    topLayout.addWidget(importPlateButton)
    topWindow.setLayout(topLayout)

    # Mid - a list of the shots with the ability to multiselect

    # Bottom
    newSeqCamButton = QtWidgets.QPushButton('Create New Static Sequence Camera', parent=mainWindow)
    newSeqCamButton.clicked.connect(newSeqCam)
    bottomWindow = QtWidgets.QLabel(parent=mainWindow)


    fillMidWindow()
    mainLayout.addWidget(topWindow)
    mainLayout.addWidget(midWindow)
    mainLayout.addWidget(newSeqCamButton)
    mainLayout.addWidget(bottomWindow)
    mainWindow.setLayout(mainLayout)
    mainWindow.show()

    return

def runMe():
    loadJsons()

    # Build the GUI to select the version of the layout to import

    setupGUI()

    return