import unreal
import json, os, sys
from PySide6 import QtWidgets, QtGui, QtCore
import os, pathlib, shutil, subprocess
import f_ImagePlatesOnOff
os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"
import cv2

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

NewQueue = None
NewExecutor = None
Queues = []
Executors = []
JobTypes = []
ShotsToRender = []

cutOutPath = '/Game/' + showVars['showName'] + '/fathomAssetContent/assets/materials/masters/matCutout/matCutout'
cutOutMaster = unreal.load_asset(cutOutPath)
cutoutShaderBlendable0 = unreal.WeightedBlendable(weight=0.0, object=cutOutMaster)
cutoutShaderBlendable1 = unreal.WeightedBlendable(weight=1.0, object=cutOutMaster)
GlobalBlendables0 = unreal.WeightedBlendables(array=[cutoutShaderBlendable0])
GlobalBlendables1 = unreal.WeightedBlendables(array=[cutoutShaderBlendable1])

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

def setLightingLevel(seq):
    #global lightLevel
    # First set the current world path
    zeroShot = seq + '_0000'
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'

    # Set the active level to the light level
    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + 'Light'

    if not unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        unreal.LevelEditorSubsystem().new_level(lvlPath)  # this creates the level, but also sets it.. *sigh*, but the new function pops up a dialogue box.. *double sigh*
        unreal.LevelEditorSubsystem().load_level(assLvl)
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        # Add the level to the world and set to the level
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                   unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
        unreal.EditorAssetLibrary().save_asset(assLvl, only_if_is_dirty=False) # save out the ASS level after we add a new sublevel
    else:  # level already exists, make it current
        unreal.LevelEditorSubsystem().set_current_level_by_name(zeroShot + '_ASS')  # Set to the ASS level first
        currWorld = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
        # only add the level to the world if it's not already in it:
        levels = unreal.EditorLevelUtils().get_levels(currWorld)
        lightLevel = None
        for lvl in levels:
            lvlStr = str(lvl)  # convert to string to parse
            lvlName = lvlStr.split('/')[-1].split('.')[0]
            if lvlName == 'Light':
                lightLevel = lvl
        if lightLevel == None:
            unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                       unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
        unreal.LevelEditorSubsystem().set_current_level_by_name('Light')

    return

def setFXLevel(seq, shot):
    #global lightLevel
    # First set the current world path
    zeroShot = seq + '_0000'
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'

    # Set the active level to the fx level
    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/fx/' + shot + '_fx'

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
        fxLevel = None
        for lvl in levels:
#            lvlStr = str(lvl)  # convert to string to parse
            lvlStr = str(lvl)  # convert to string to parse
            lvlName = lvlStr.split('/')[-1].split('.')[0]
            if lvlName == (shot + '_fx'):
                fxLevel = lvl
        if fxLevel == None:
            unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                       unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
        unreal.LevelEditorSubsystem().set_current_level_by_name(shot + '_fx')

    return

def setCRDLevel(seq, shot):
    #global lightLevel
    # First set the current world path
    zeroShot = seq + '_0000'
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq+ '_ASS'

    # Set the active level to the crd level
    lvlPath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/crd/' + shot + '_crd'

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
        fxLevel = None
        for lvl in levels:
            lvlStr = str(lvl)  # convert to string to parse
            lvlName = lvlStr.split('/')[-1].split('.')[0]
            if lvlName == (shot + '_crd'):
                fxLevel = lvl
        if fxLevel == None:
            unreal.EditorLevelUtils.add_level_to_world(currWorld, lvlPath,
                                                       unreal.LevelStreamingAlwaysLoaded)  # this sets the level as well.. woo hoo!
        unreal.LevelEditorSubsystem().set_current_level_by_name(shot + '_crd')

    return

def findLightingVers() :
    global seqVersionsList
    global seqComboBox
    #global versComboBox
    #global currentVersionLabel

    #versComboBox.clear()
    seq = seqComboBox.currentText()

    shotName = seq + '_0000'

    publishPath =productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shotName + '/lgt/'

    if os.path.exists(publishPath) :
        publishedVersions = os.listdir(publishPath)

        if os.path.exists(publishPath + '/000.lnk') :
            publishedVersions.remove('000.lnk') # remove version 000
        publishedVersions.reverse()
        #versComboBox.addItems(publishedVersions)

    #currentVer = getCurrentLightVersion(seq, shotName)
    #currentVersionLabel.setText('Current Light Version: ' + currentVer)

    if len(publishedVersions) > 0:
        return publishedVersions[0]
    else:
        return None

def getCurrentRenderVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/lgt/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver):
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def getCurrentLightVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/shots/' + seq + '/' + shot + '/lgt/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver):
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def getCurrentFXVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/shots/' + seq + '/' + shot + '/fx/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver):
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def getPublishedFXVersion(seq, shot):
    maxVersion = ['None']
    pubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/fx/'
    if os.path.exists(pubPath):
        versions = os.listdir(pubPath)
        if os.path.exists(pubPath + '/000.lnk'):
            versions.remove('000.lnk')  # remove version 000
        versions.sort(reverse=True)
        if len(versions) > 0:
            maxVersion = versions

    return maxVersion

def findAllHiddenLevels(seq, shot):
    global shotList

    seqKeys = list(shotList.keys())
    shotKeys = []

    if (seq in seqKeys):
        shotKeys = list(shotList[seq].keys())

    hiddenLevels = []

    for sh in shotKeys:
        if sh == shot:
            continue
        else:
            hiddenLevels.append(sh + '_anm')
            hiddenLevels.append(sh + '_fx')
            hiddenLevels.append(sh + '_crd')

    return hiddenLevels

def findAllVisLevels(seq, shot):
    global shotList

    visLevels = []

    #visLevels.append('Layout')
    visLevels.append('Light')
    visLevels.append(shot + '_anm')
    visLevels.append(shot + '_fx')
    visLevels.append(shot + '_crd')

    return visLevels

def loadSequencers(seq, shot):
    global shotList
    #print ("LOOOKIE HERE1! " + seq + "  " + shot)

    animStart = shotList[seq][shot]['head_in']
    animStop = shotList[seq][shot]['tail_out'] + 1
    cutIn = shotList[seq][shot]['cut_in']
    cutOut = shotList[seq][shot]['cut_out']

    frame_rate = unreal.FrameRate(numerator=24, denominator=1)

    world = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object

    # Create our sequencer and load each fbx.. fingers and toes crossed

    # If there is a cut, load that otherwise load the shot sequencer

    # Create a temporary sequence in the shot asset folder
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot
    sequenceAsset = package_path + '/' + shot + '_CUT'
    if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        sequenceAsset = package_path + '/' + shot + '_SEQ'
        if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset): # create the shot sequencer it if it doesn't exist
            sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_SEQ', package_path,
                                                                               unreal.LevelSequence,
                                                                               unreal.LevelSequenceFactoryNew())
            sequence.set_display_rate(frame_rate)
            # Set to SG range
            sequence.set_playback_start(animStart)
            sequence.set_playback_end(animStop)
            sequence.set_view_range_start(animStart / 24)
            sequence.set_view_range_end(animStop / 24)
            sequence.set_work_range_start(animStart / 24)
            sequence.set_work_range_end(animStop / 24)
    sequence = unreal.load_asset(sequenceAsset)
    unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(sequence)

    # Look for the visibility track and sections, then set all other shots to hidden
    allMasterTracks = sequence.get_master_tracks()
    # visTrack = None
    # for track in allMasterTracks:
    #     if track.__class__ == unreal.MovieSceneLevelVisibilityTrack:
    #         visTrack = track
    #         #print("LOOOKIE HERE1! Found VIS Track!!")
    #
    #         # Get existing sections and change start/end frame and visibility members
    #         sections = visTrack.get_sections()
    #         for section in sections:
    #             if section.get_visibility() == unreal.LevelVisibility.VISIBLE:
    #                 level_vis_visible_section = section
    #             elif section.get_visibility() == unreal.LevelVisibility.HIDDEN:
    #                 level_vis_hidden_section = section
    #         break
    #
    # # Add the visibility track, if not already there.
    # if visTrack == None:
    #     visTrack = sequence.add_master_track(track_type=unreal.MovieSceneLevelVisibilityTrack)
    #     level_vis_visible_section = visTrack.add_section()
    #     level_vis_hidden_section = visTrack.add_section()
    #
    #     level_vis_visible_section.set_start_frame_bounded(True)
    #     level_vis_visible_section.set_end_frame_bounded(True)
    #     level_vis_visible_section.set_start_frame(animStart)
    #     level_vis_visible_section.set_end_frame(animStop)
    #     level_vis_visible_section.set_visibility(unreal.LevelVisibility.VISIBLE)
    #     level_vis_visible_section.set_row_index(0)
    #     level_vis_hidden_section.set_start_frame_bounded(True)
    #     level_vis_hidden_section.set_end_frame_bounded(True)
    #     level_vis_hidden_section.set_start_frame(animStart)
    #     level_vis_hidden_section.set_end_frame(animStop)
    #     level_vis_hidden_section.set_visibility(unreal.LevelVisibility.HIDDEN)
    #     level_vis_hidden_section.set_row_index(1)
    #
    #     # Set all other anm levels to be hidden.
    #
    #     visLevels = findAllVisLevels(seq, shot)
    #     level_vis_visible_section.set_level_names(visLevels)
    #
    #     hiddenLevels = findAllHiddenLevels(seq, shot)
    #     level_vis_hidden_section.set_level_names(hiddenLevels)

    if not sequenceAsset.endswith('_CUT'):
        # Add in the light subsequence if not already there
        lightSubsequenceTrack = None
        for track in allMasterTracks:
            if track.__class__ == unreal.MovieSceneSubTrack and track.get_display_name() == 'Light':
                lightSubsequenceTrack = track # Track found, just set the new range
                sections = lightSubsequenceTrack.get_sections()
                for section in sections:
                    section.set_start_frame_bounded(True)
                    section.set_end_frame_bounded(True)
                    section.set_start_frame(animStart)
                    section.set_end_frame(animStop)

        if lightSubsequenceTrack == None: # no track found, add the track
            package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/lgt'
            lightSequenceAsset = package_path + '/' + shot + '_lgt_sequence'
            if unreal.EditorAssetLibrary.does_asset_exist(lightSequenceAsset):
                lightSequence = unreal.load_asset(lightSequenceAsset)
            else:
                lightSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_lgt_sequence', package_path,
                                                                                   unreal.LevelSequence,
                                                                                   unreal.LevelSequenceFactoryNew())
                lightSequence.set_display_rate(frame_rate)
                lightSequence.set_playback_start(animStart)
                lightSequence.set_playback_end(animStop)
                lightSequence.set_view_range_start(animStart / 24)
                lightSequence.set_view_range_end(animStop / 24)
                lightSequence.set_work_range_start(animStart / 24)
                lightSequence.set_work_range_end(animStop / 24)
            lightSubsequenceTrack = sequence.add_master_track(track_type=unreal.MovieSceneSubTrack)
            lightSubsequenceTrack.set_display_name('Light')
            section = lightSubsequenceTrack.add_section()
            section.set_sequence(lightSequence)
            section.set_start_frame_bounded(True)
            section.set_end_frame_bounded(True)
            section.set_start_frame(animStart)
            section.set_end_frame(animStop)

        # Add in the fx subsequence if not already there
        fxSubsequenceTrack = None
        for track in allMasterTracks:
            if track.__class__ == unreal.MovieSceneSubTrack and track.get_display_name() == 'FX':
                fxSubsequenceTrack = track # Track found, just set the new range
                sections = fxSubsequenceTrack.get_sections()
                for section in sections:
                    section.set_start_frame_bounded(True)
                    section.set_end_frame_bounded(True)
                    section.set_start_frame(animStart)
                    section.set_end_frame(animStop)

        if fxSubsequenceTrack == None: # no track found, add the track
            package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/fx'
            fxSequenceAsset = package_path + '/' + shot + '_fx_sequence'
            if unreal.EditorAssetLibrary.does_asset_exist(fxSequenceAsset):
                fxSequence = unreal.load_asset(fxSequenceAsset)
            else:
                fxSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_fx_sequence',
                                                                                        package_path,
                                                                                        unreal.LevelSequence,
                                                                                        unreal.LevelSequenceFactoryNew())
                fxSequence.set_display_rate(frame_rate)
                fxSequence.set_playback_start(animStart)
                fxSequence.set_playback_end(animStop)
                fxSequence.set_view_range_start(animStart / 24)
                fxSequence.set_view_range_end(animStop / 24)
                fxSequence.set_work_range_start(animStart / 24)
                fxSequence.set_work_range_end(animStop / 24)
            fxSubsequenceTrack = sequence.add_master_track(track_type=unreal.MovieSceneSubTrack)
            fxSubsequenceTrack.set_display_name('FX')
            section = fxSubsequenceTrack.add_section()
            section.set_sequence(fxSequence)
            section.set_start_frame_bounded(True)
            section.set_end_frame_bounded(True)
            section.set_start_frame(animStart)
            section.set_end_frame(animStop)

        # Add in the fx subsequence if not already there
        crdSubsequenceTrack = None
        for track in allMasterTracks:
            if track.__class__ == unreal.MovieSceneSubTrack and track.get_display_name() == 'Crowd':
                crdSubsequenceTrack = track  # Track found, just set the new range
                sections = crdSubsequenceTrack.get_sections()
                for section in sections:
                    section.set_start_frame_bounded(True)
                    section.set_end_frame_bounded(True)
                    section.set_start_frame(animStart)
                    section.set_end_frame(animStop)

        if crdSubsequenceTrack == None:  # no track found, add the track
            package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/crd'
            crdSequenceAsset = package_path + '/' + shot + '_crd_sequence'
            if unreal.EditorAssetLibrary.does_asset_exist(crdSequenceAsset):
                crdSequence = unreal.load_asset(crdSequenceAsset)
            else:
                crdSequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_crd_sequence',
                                                                                     package_path,
                                                                                     unreal.LevelSequence,
                                                                                     unreal.LevelSequenceFactoryNew())
                crdSequence.set_display_rate(frame_rate)
                crdSequence.set_playback_start(animStart)
                crdSequence.set_playback_end(animStop)
                crdSequence.set_view_range_start(animStart / 24)
                crdSequence.set_view_range_end(animStop / 24)
                crdSequence.set_work_range_start(animStart / 24)
                crdSequence.set_work_range_end(animStop / 24)
            crdSubsequenceTrack = sequence.add_master_track(track_type=unreal.MovieSceneSubTrack)
            crdSubsequenceTrack.set_display_name('Crowd')
            section = crdSubsequenceTrack.add_section()
            section.set_sequence(crdSequence)
            section.set_start_frame_bounded(True)
            section.set_end_frame_bounded(True)
            section.set_start_frame(animStart)
            section.set_end_frame(animStop)

        # Refresh to visually see the new tracks and sections added
        unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

        # save the sequencer
        unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)

def createDefaults():
    global seqComboBox
    global midWindow
    global bottomWindow
    global GlobalBlendables0

    seq = seqComboBox.currentText()

    # Set the lighting level - creating if it doesn't exist
    setLightingLevel(seq)
    allActors = unreal.EditorActorSubsystem().get_all_level_actors()
    actorNames = []
    for actor in allActors:
        actorNames.append(actor.get_actor_label(create_if_none=False))
    # Create the default post process volume with all the right settings, if it doesn't exist
    if 'PostProcessVolume' not in actorNames:
        postProcessVolActor = unreal.EditorLevelLibrary().spawn_actor_from_class(unreal.PostProcessVolume, [0, 0, 0], [0, 0, 0])
        # Set all the PostProcessVolume attributes
        postProcessSettings = unreal.PostProcessSettings()
        postProcessSettings.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
        postProcessSettings.set_editor_property('override_auto_exposure_method', True)
        postProcessSettings.set_editor_property('auto_exposure_bias', 1.0)
        postProcessSettings.set_editor_property('override_auto_exposure_bias', True)
        postProcessSettings.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
        postProcessSettings.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
        postProcessSettings.set_editor_property('auto_exposure_min_brightness', 0.0)
        postProcessSettings.set_editor_property('override_auto_exposure_min_brightness', True)
        postProcessSettings.set_editor_property('auto_exposure_max_brightness', 0.0)
        postProcessSettings.set_editor_property('override_auto_exposure_max_brightness', True)
        postProcessSettings.set_editor_property('bloom_method', unreal.BloomMethod.BM_SOG)
        postProcessSettings.set_editor_property('override_bloom_method', True)
        postProcessSettings.set_editor_property('bloom_intensity', 0.0)
        postProcessSettings.set_editor_property('override_bloom_intensity', True)
        postProcessSettings.set_editor_property('lens_flare_intensity', 0.0)
        postProcessSettings.set_editor_property('override_lens_flare_intensity', True)
        postProcessSettings.set_editor_property('vignette_intensity', 0.0)
        postProcessSettings.set_editor_property('override_vignette_intensity', True)
        postProcessSettings.set_editor_property('motion_blur_amount', 0.0)
        postProcessSettings.set_editor_property('override_motion_blur_amount', True)

        postProcessSettings.set_editor_property('dynamic_global_illumination_method', unreal.DynamicGlobalIlluminationMethod.LUMEN)
        postProcessSettings.set_editor_property('override_dynamic_global_illumination_method', True)
        postProcessSettings.set_editor_property('reflection_method', unreal.ReflectionMethod.LUMEN)
        postProcessSettings.set_editor_property('override_reflection_method', True)

        postProcessSettings.set_editor_property('lumen_reflection_quality', 2.0)
        postProcessSettings.set_editor_property('override_lumen_reflection_quality', True)
        postProcessSettings.set_editor_property('lumen_ray_lighting_mode', unreal.LumenRayLightingModeOverride.HIT_LIGHTING)
        postProcessSettings.set_editor_property('override_lumen_ray_lighting_mode', True)

        postProcessSettings.weighted_blendables = GlobalBlendables0
        postProcessVolActor.settings = postProcessSettings
        postProcessVolActor.unbound = True

    # Create the default directional light, skylight, and so on.
    if 'DirectionalLight' not in actorNames:
        directionalLightActor = unreal.EditorLevelLibrary().spawn_actor_from_class(unreal.DirectionalLight, [0, 0, 0],
                                                                                   [0, -45, 0])

        # TODO: Find how to set intensity to 6.0 and how to set color temp to 4500
        # TODO: Set Lumen reflection to Hit mode

    # Put the sequencers inside each shot's sequencer
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)
        if checkBox.isChecked():
            shotName = midWindow.item(row, 0).text()
            # Load the sequencers - creating then if they don't exit
            loadSequencers(seq, shotName)
            # Create the shot fx level
            setFXLevel(seq, shotName)

            # Create the shot crd level
            setCRDLevel(seq, shotName)

    return

def doPublishLight():
    global confirmButton
    global PubInfoLabel
    global PubConfirmWindow
    global EditLine
    global usersComboBox
    global seqComboBox

    seq = seqComboBox.currentText()
    artist = usersComboBox.currentText()
    # Get the user comments
    confirmButton.clicked.disconnect()
    confirmButton.clicked.connect(publishLight)
    publishText = "Publishing Lighting:\n"

    publishText += '\t For: ' + artist + '\tSequence: ' + seq + '\n'
    PubInfoLabel.setText(publishText)
    PubConfirmWindow.show()

    return

def publishLight():
    global PubConfimWindow
    global seqComboBox
    global InfoLabel
    global seqList
    global seqTasksList
    global shotList
    global users

    seq = seqComboBox.currentText()
    artist = usersComboBox.currentText()
    # Get the latest publish version and add one to that for our version

    maxVer = findLightingVers()
    if maxVer == None:
        maxVer = '001'
    else:
        maxVer = str(int(maxVer) + 1).zfill(3)

    # Copy the sequence lighting folder to it
    zeroShot = seq + '_0000'
    lightPubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + zeroShot + '/lgt/' + maxVer + '/'
    srcPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/shots/' + seq + '/' + zeroShot + '/lgt/'
    shutil.copytree(srcPath, lightPubPath, symlinks=False, ignore=None, ignore_dangling_symlinks=False,
                    dirs_exist_ok=False)

    #TODO: Copy each of the shot's light sequencer as well

    shots = list(shotList[seq].keys())
    for shot in shots:
        lightPubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + zeroShot + '/lgt/' + maxVer + '/' + shot + '/lgt/'
        srcPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/shots/' + seq + '/' + shot + '/lgt/'
        if os.path.exists(srcPath):
            shutil.copytree(srcPath, lightPubPath, symlinks=False, ignore=None, ignore_dangling_symlinks=False,
                        dirs_exist_ok=False)

    # Push version to shotgun under the sequence version
    # Create the shotgun version object and link it to the right task
    description = EditLine.text()
    seqID = seqList[seq]['id']
    taskID = seqTasksList[seq]['Lighting']['id']
    userID = users[usersComboBox.currentText()]['id']

    command = "P:\\peach\\admin\\pipelineTools\\peachSGTools.exe -addSeqVersion " \
              + maxVer + ' ' + str(seqID) + ' ' + str(taskID) + ' ' + str(userID) + ' \"' + description + '\"'

    subprocess.call(command)  # send this to the cloud and don't look back

    InfoLabel.clear()
    InfoLabel.setText("Lighting published for: " + seq + "    version: " + maxVer + "\n")

    # Hide the pub confirm window
    PubConfirmWindow.hide()
    return

def doPublishFX():
    global confirmButton
    global PubInfoLabel
    global PubConfirmWindow
    global EditLine
    global usersComboBox
    global seqComboBox

    seq = seqComboBox.currentText()
    artist = usersComboBox.currentText()
    # Get the user comments
    confirmButton.clicked.disconnect()
    confirmButton.clicked.connect(publishFX)
    publishText = "Publishing FX:\n"

    publishText += '\t For: ' + artist + '\tSequence: ' + seq + '\n'
    PubInfoLabel.setText(publishText)
    PubConfirmWindow.show()
    return

def publishFX():
    global PubConfimWindow
    global seqComboBox
    global InfoLabel
    global shotTasksList
    global shotList
    global midWindow
    global seqList
    global users

    seq = seqComboBox.currentText()
    artist = usersComboBox.currentText()
    # Get the latest publish version and add one to that for our version
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)

        if checkBox.isChecked():
            shot = midWindow.item(row, 0).text()

            maxVer = getPublishedFXVersion(seq, shot)
            if maxVer == ['None']:
                maxVer = '001'
            else:
                maxVer = str(int(maxVer[0]) + 1).zfill(3)

            # Copy the sequence fx folder to it
            lightPubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/fx/' + maxVer + '/'
            srcPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/shots/' + seq + '/' + shot + '/fx/'
            shutil.copytree(srcPath, lightPubPath, symlinks=False, ignore=None, ignore_dangling_symlinks=False,
                            dirs_exist_ok=False)

            # Push version to shotgun under the sequence version
            # Create the shotgun version object and link it to the right task
            description = EditLine.text()
            seqID = seqList[seq]['id']
            shotID = shotList[seq][shot]['id']
            taskID = shotTasksList[seq][shot]['FX/Lighting']['id']
            userID = users[usersComboBox.currentText()]['id']

            command = "P:\\peach\\admin\\pipelineTools\\peachSGTools.exe -addShotVersion " \
                      + maxVer + ' ' + str(shotID) + ' ' + str(taskID) + ' ' + str(userID) + ' \"' + description + '\"'

            subprocess.call(command)  # send this to the cloud and don't look back

            InfoLabel.clear()
            InfoLabel.setText("FX published for: " + seq + " " + shot + "    version: " + maxVer + "\n")

    fillMidWindow()
    PubConfirmWindow.hide()

def getCurrentAnimVersion(seq, shot):
    maxVersion = 'None'
    shotPath = productionArea + '/'  + showVars['showName'] + '/prd/'  + showVars['shotArea'] + '/' + seq + '/unreal/Content/'  + showVars['showName'] + '/shots/' + seq + '/' + shot + '/anm/'
    if os.path.exists(shotPath):
        versions = os.listdir(shotPath)
        realDirs = []
        for ver in versions:
            if os.path.isdir(shotPath + '/' + ver):
                realDirs.append(ver)
        realDirs.sort()
        if len(realDirs) > 0:
            maxVersion = realDirs[-1]

    return maxVersion

def OnQueueFinishedCallback(executor, success):
    global NewQueue
    global NewExecutor

    global Queues
    global Executors
    global JobTypes
    global ShotsToRender
    global seqComboBox
    global mp4Gen
    global InfoLabel

    seq = seqComboBox.currentText()

    unreal.log("Render completed. Success: " + str(success) + " " + ShotsToRender[0] + " " + JobTypes[0])
    SetJobStopState(JobTypes[0], seq, ShotsToRender[0])

    # Delete our reference too, so we don't keep it alive.
    if NewQueue != None:
        del NewQueue
        NewQueue = None
    if NewExecutor != None:
        del NewExecutor
        NewExecutor = None

    # TODO:// Put in the code to make the movies here
    if mp4Gen.isChecked() and JobTypes[0] == 'BTY':
        shotName = ShotsToRender[0]
        InfoLabel.setText("Generating mp4 for " + shotName)
        currVers = getCurrentRenderVersion(seq, shotName)
        if currVers == 'None':
            currVers = '001'

        shotPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars[
            'shotArea'] + '/' + seq + '/' + shotName + '/lgt/'
        renderPath = shotPath + '/' + currVers + '/' + JobTypes[0] + '/'
        renderContents = os.listdir(renderPath)
        fileExt = renderContents[0].split('.')[-1]
        if os.path.exists(renderPath) and fileExt in ['exr', 'jpg', 'png']: #only support these 3 right now
            images = [img for img in os.listdir(renderPath) if img.endswith(fileExt) and not img.startswith('.')]
            images.sort()
            imgArray = []
            for filename in images:
                img = cv2.imread(os.path.join(renderPath, filename), cv2.IMREAD_ANYCOLOR | cv2.IMREAD_ANYDEPTH)
                if fileExt == 'exr':
                    img8 = (img * 255).astype('uint8')
                else:
                    img8 = img #TODO:// double check that 8 bit jpg and png are in fact stored 0-255 rather than 0-1
                height, width, layers = img8.shape
                size = (width, height)
                imgArray.append(img8)

            # Get the path to the video file based on anm version
            animVers = getCurrentAnimVersion(seq, shotName)
            videoFile = productionArea + '/'  + showVars['showName'] + '/pub/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/' + animVers + '/' + shotName + '_anm_v0' + animVers + '.mp4'
            out = cv2.VideoWriter(videoFile, cv2.VideoWriter_fourcc(*'mp4v'), 24, size)
            for i in range(len(imgArray)):
                out.write(imgArray[i])
            out.release()
        elif fileExt == 'mov': # Copy to anim folder
            animVers = getCurrentAnimVersion(seq, shotName)
            videoFile = productionArea + '/' + showVars['showName'] + '/pub/' + showVars[
                'shotArea'] + '/' + seq + '/' + shotName + '/anm/' + animVers + '/' + shotName + '_anm_v0' + animVers + '.mov'
            shutil.copy(renderPath + '/' + renderContents[0], videoFile)

    if len(Executors) > 1:
        Executors.pop(0) # Pop ourselves off
        Queues.pop(0) # Pop ourselves off
        JobTypes.pop(0)
        ShotsToRender.pop(0)
        NewExecutor = Executors[0]
        NewQueue = Queues[0]
        SetJobStartState(JobTypes[0], seq, ShotsToRender[0])
        NewExecutor.execute(NewQueue)

    InfoLabel.setText(ShotsToRender[0] + " done Rendering!")

    return

def OnIndividualJobFinishedCallback(params):
    unreal.log("Individual job completed")


def SetJobStopState(inType, seq, shot):
    global GlobalBlendables0
    global GlobalBlendables1
    global globalAllActors

    if inType == 'BTY':  # nothing to do for beauty
        return
    if inType == 'FX':  # need to turn on the post process
        PVActor = None
        for actor in globalAllActors:
            if actor.get_actor_label() == 'PostProcessVolume':
                PVActor = actor
                break
        if PVActor != None:  # Have to use an object assignment as changing the weight in python doesn't take. Go figure.
            PVActor.settings.weighted_blendables = GlobalBlendables0  # set the weight to full for holdout against the fx
    if inType == 'AOV' or inType == 'MV':
        # Reset the visibility tracks
        fxLvl = shot + '_fx'

        package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot
        sequenceAsset = package_path + '/' + shot + '_CUT'
        if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset): # Render the CUT if it's there
            sequenceAsset = package_path + '/' + shot + '_SEQ'
        if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
            level_vis_visible_section = None
            level_vis_hidden_section = None
            visTrack = None
            sequence = unreal.load_asset(sequenceAsset)
            allMasterTracks = sequence.get_master_tracks()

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

            visLevels = findAllVisLevels(seq, shot)
            level_vis_visible_section.set_level_names(visLevels)

            hiddenLevels = findAllHiddenLevels(seq, shot)
            level_vis_hidden_section.set_level_names(hiddenLevels)

            # Refresh to visually see the new tracks and sections added
            unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

            # save the sequencer
            unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    return

def SetJobStartState(inType, seq, shot):
    global GlobalBlendables0
    global GlobalBlendables1
    global globalAllActors

    loadSequencers(seq, shot)

    if inType == 'BTY': # nothing to do for beauty
        return
    if inType == 'FX': # need to turn on the post process
        PVActor = None
        for actor in globalAllActors:
            if actor.get_actor_label() == 'PostProcessVolume':
                PVActor = actor
                break
        if PVActor != None: # Have to use an object assignment as changing the weight in python doesn't take. Go figure.
            PVActor.settings.weighted_blendables = GlobalBlendables1 # set the weight to full for holdout against the fx

    if inType == 'AOV' or inType == 'MV':
        # Move the fx level from the visible track to the hidden track
        fxLvl = shot + '_fx'

        package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot
        sequenceAsset = package_path + '/' + shot + '_CUT'
        if not unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):  # Render the CUT if it's there
            sequenceAsset = package_path + '/' + shot + '_SEQ'
        if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
            level_vis_visible_section = None
            level_vis_hidden_section = None
            visTrack = None

            sequence = unreal.load_asset(sequenceAsset)
            allMasterTracks = sequence.get_master_tracks()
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

            visLevels = findAllVisLevels(seq, shot)
            visLevels.remove(fxLvl)
            level_vis_visible_section.set_level_names(visLevels)

            hiddenLevels = findAllHiddenLevels(seq, shot)
            hiddenLevels.append(fxLvl)
            level_vis_hidden_section.set_level_names(hiddenLevels)

            # Refresh to visually see the new tracks and sections added
            unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

            # save the sequencer
            unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)

    return

def renderShotsByType(inType):
    global seqComboBox
    global midWindow
    global bottomWindow
    global NewQueue
    global NewExecutor
    global renderToNewVers
    global SubsystemExecutor
    global seq
    global shotName

    global techEnabled
    global techDistance
    global techVelocity
    global techRadar

    global Queues
    global Executors

    seq = seqComboBox.currentText()
    zeroShot = seq + '_0000'
    assLvl = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + seq + '_ASS'
    typeLower = inType.lower()

    # Turn off the image plates
    f_ImagePlatesOnOff.ImagePlatesOff()

    # Render out the shots with the basic setups
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)

        if checkBox.isChecked():
            shotName = midWindow.item(row, 0).text()
            # Load the sequencers - creating then if they don't exit
            #loadSequencers(seq, shotName)
            subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
            pipelineQueue = subsystem.get_queue()

            NewQueue = unreal.MoviePipelineQueue()
            NewQueue.copy_from(pipelineQueue)
            for job in NewQueue.get_jobs():

                if job.job_name == inType:
                    print (job.job_name)
                    # Get the outDir based on what's already out on disk
                    shotPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shotName + '/lgt/'
                    if not os.path.exists(shotPath):
                        pathlib.Path(shotPath).mkdir(parents=True, exist_ok=True)

                    currVers = getCurrentRenderVersion(seq, shotName)
                    if renderToNewVers.isChecked():
                        if currVers == 'None':
                            currVers = '001'
                        else:
                            currVers = str(int(currVers) + 1).zfill(3)
                    if currVers == 'None':
                        currVers = '001'

                    config = job.get_configuration()

                    outputSetting = config.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
                    burnInSetting = config.find_or_add_setting_by_class(unreal.MoviePipelineBurnInSetting)

                    # Clean Scene of Pre-Existing UI Actors
                    allActors = unreal.EditorLevelLibrary.get_all_level_actors()
                    for actor in allActors:
                        if "Fathom_ActorDistanceToCam" in str(actor):
                            unreal.EditorLevelLibrary.destroy_actor(actor)
                        if "Fathom_ActorSpeed" in str(actor):
                            unreal.EditorLevelLibrary.destroy_actor(actor)

                    techBurnInWidget = unreal.EditorAssetLibrary.load_blueprint_class('/Game/fathom/fathomShotContent/techVis/F_TechBurnIn')
                    techBurnInWidget = unreal.get_default_object(techBurnInWidget)

                    if techEnabled.isChecked() == 0:
                        config.remove_setting(burnInSetting)
                        techBurnInWidget.set_editor_property("canMiniMap", False)
                    else:
                        if techDistance.isChecked() or techVelocity.isChecked():
                            setupActorOverlay()
                        if techRadar.isChecked():
                            techBurnInWidget.set_editor_property("canMiniMap", True)
                        else:
                            techBurnInWidget.set_editor_property("canMiniMap", False)




                    outputSetting.output_directory = unreal.DirectoryPath(shotPath + '/' + currVers + '/' + typeLower + '/')
                    outputSetting.file_name_format = shotName + '_' + typeLower + '.{frame_number}'
                    job.set_configuration(config)
                    # Set the sequence
                    levelSequencePath = '/Game/' + showVars['showName'] + '/' + showVars[
                        'shotArea'] + '/' + seq + '/' + shotName + '/' + shotName + '_CUT'
                    if not unreal.EditorAssetLibrary.does_asset_exist(levelSequencePath):  # Render the CUT if it's there
                        levelSequencePath = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shotName + '/' + shotName + '_SEQ'


                    job.map = unreal.SoftObjectPath(assLvl)
                    job.sequence = unreal.SoftObjectPath(levelSequencePath)
                else:
                    NewQueue.delete_job(job)

            # Run the render
            # No need to post process the bty pass
            NewExecutor = unreal.MoviePipelinePIEExecutor()
            NewExecutor.on_executor_finished_delegate.add_callable_unique(OnQueueFinishedCallback)
            NewExecutor.on_individual_job_work_finished_delegate.add_callable_unique(OnIndividualJobFinishedCallback) # not used right now

            # Setting up our own queue - BUT really should be using their on_individual_job_work_started_delegate (new as of 5.1)
            Executors.append(NewExecutor)
            Queues.append(NewQueue)
            JobTypes.append(inType)
            ShotsToRender.append(shotName)

    return

def renderShots():
    global renderBTY
    global renderFX
    global renderAOVMV
    global globalAllActors
    global seqComboBox
    global Queues
    global Executors
    global JobTypes
    global ShotsToRender
    global autoLoadQ

    Queues = []
    Executors = []
    JobTypes = []
    ShotsToRender = []

    seq = seqComboBox.currentText()
    zeroShot = seq + '_0000'
    assLvl = seq + '_ASS'

    unreal.LevelEditorSubsystem().set_current_level_by_name(assLvl)
    globalAllActors = unreal.EditorActorSubsystem().get_all_level_actors()




    # Auto load the MRQ
    if autoLoadQ.isChecked():
        subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
        pathToQueue = '/Game/' + 'fathom' + '/fathomShotContent/lgt/KMM_ShotRenderQueue'
        queueObj = unreal.load_asset(pathToQueue)
        subsystem.load_queue(queueObj, prompt_on_replacing_dirty_queue=False)

    if renderBTY.isChecked():
        renderShotsByType('BTY')
    if renderFX.isChecked():
        renderShotsByType('FX')
    if renderAOVMV.isChecked():
        renderShotsByType('AOV')
        renderShotsByType('MV')

    # Kick off the first job after all the whole queue is setup
    SetJobStartState(JobTypes[0], seq, ShotsToRender[0])
    Executors[0].execute(Queues[0])

    return

def selectAll():
    global midWindow
    global allSelected

    numRows = midWindow.rowCount()
    allSelected = not allSelected

    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)
        checkBox.setChecked(allSelected)
    return

def fillMidWindow():
    global midWindow
    global shotList
    global seqComboBox
    global InfoLabel

    midWindow.clear()
    seq = seqComboBox.currentText()

    midWindow.setColumnCount(4)
    midWindow.setHorizontalHeaderLabels(['Shot', 'Pub FX Ver', 'Curr FX Ver', 'Select'])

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
            pubVersions = getPublishedFXVersion(seq, shot)
            # Get the current version
            curVersion = getCurrentFXVersion(seq, shot)

            midWindow.setItem(rowCount, 0, QtWidgets.QTableWidgetItem(shot))
            midWindow.setItem(rowCount, 1, QtWidgets.QTableWidgetItem(pubVersions[0]))
            midWindow.setItem(rowCount, 2, QtWidgets.QTableWidgetItem(curVersion))
            checkBox = QtWidgets.QCheckBox(parent=midWindow)
            checkBox.setStyleSheet("text-align: center; margin-left:50%; margin-right:50%;")
            midWindow.setCellWidget(rowCount, 3, checkBox)

            rowCount += 1
    header = midWindow.horizontalHeader()
    header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
    midWindow.resizeColumnToContents(3)

    InfoLabel.clear()
    if errTxt != '':
        InfoLabel.setText(errTxt)
    return

def setupActorOverlay():
    global seqComboBox
    global midWindow
    global seq
    global shotName

    global techDistance
    global techVelocity

    editorAssetLibrary = unreal.EditorAssetLibrary
    editorLevelLibrary = unreal.EditorLevelLibrary

    # Load TechVis Blueprint Classes
    actorDistanceBP = editorAssetLibrary.load_blueprint_class('/Game/fathom/fathomShotContent/techVis/Fathom_BurnIn_BP/Fathom_ActorDistanceToCam')
    actorVelocityBP = editorAssetLibrary.load_blueprint_class('/Game/fathom/fathomShotContent/techVis/Fathom_BurnIn_BP/Fathom_ActorSpeed')


    # Load Shot ANM Streaming Level
    world = unreal.EditorLevelLibrary.get_editor_world()
    allLevels = unreal.EditorLevelUtils.get_levels(world)
    for i in allLevels:
        if shotName + "_anm" in str(i):
            anmLevel = i  # Anim Level
            anmLevelPackageName = anmLevel.get_package().get_name()
            anmStreamingLevel = unreal.GameplayStatics.get_streaming_level(world, anmLevelPackageName)


    # Load manifest JSON file
    path = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shotName + "/anm/000/"
    jsonFile = path + "anm.json"

    f = open(jsonFile)
    anmData = json.load(f)

    characters = []
    for index in list(anmData.keys()):
        type = anmData[str(index)]["assetType"]
        if "chr" in type:
            characters.append(index)

    pathItems = os.listdir(path)
    unrealChars = []  # This list will return the names of Actor Characters as they appear in the Outliner
    unrealActors = [] # This list will return the object references to the Actor Characters
    for item in pathItems[:]:
        for char in characters:
            if char in item:
                char = item.split(".")[0]
                unrealChars.append(char)
                actorName = char.split("_")[0]

                allActors = editorLevelLibrary.get_all_level_actors()
                for actor in allActors:
                    if actorName in str(actor) and "rig" not in str(actor) and shotName in str(actor):
                        print("ShotName: " + shotName)
                        gate = 1
                        for i in unrealActors:
                            if str(actor) in str(i):
                                gate = 0
                        if gate == 1:
                            print("Added To List: " + str(actor))
                            unrealActors.append(actor)

    index = -1
    for actor in unrealActors:
        index = index + 1
        strIndex = str(index).zfill(3)
        actorArray = unreal.Array(unreal.Actor)
        actorArray = []
        print("Adding Components To: " + str(actor))

        if techDistance == True:
            spawnActorDistBP = editorLevelLibrary.spawn_actor_from_class(actorDistanceBP, location=[0.0, 0.0, 0.0], rotation=[0.0, 0.0, 0.0])
            spawnActorDistBP.set_actor_label("fathom_ActorDistance_" + strIndex)
            # spawnActorDistBP.set_editor_property('actorToAttach', actor)
            actorArray.append(spawnActorDistBP)

        if techVelocity == True:
            spawnActorVelBP = editorLevelLibrary.spawn_actor_from_class(actorVelocityBP, location=[0.0, 0.0, 0.0], rotation=[0.0, 0.0, 0.0])
            spawnActorVelBP.set_actor_label("fathom_ActorVelocity_" + strIndex)
            # spawnActorDistBP.set_editor_property('actorToAttach', actor)
            actorArray.append(spawnActorVelBP)


        if actorArray != 0:
            unreal.EditorLevelUtils.move_actors_to_level(actorArray, anmStreamingLevel, False, False)
            attachment = unreal.AttachmentRule.SNAP_TO_TARGET

            # After the actors are moved to another level, their Actor Object reference changes for some reason, this block of code will refind them and parent them to the right Char
            allActors = unreal.EditorLevelLibrary.get_all_level_actors()
            for bp in allActors:
                bpName = bp.get_actor_label()
                if "fathom_Actor" in bpName:
                    if strIndex in bpName:
                        fathomBP = bp
                        fathomBP.set_editor_property('actorToAttach', actor)
                        fathomBP.attach_to_actor(actor, "jnt_Neck", attachment, attachment, attachment, False)




def setupGUI():
    global seqList
    global users
    global usersComboBox
    global seqComboBox
    global versComboBox
    global mainWindow
    global midWindow
    global bottomWindow
    global InfoLabel
    global currentVersionLabel
    global allSelected
    global renderToNewVers
    global renderBTY
    global renderFX
    global renderAOVMV
    global PubConfirmWindow
    global confirmButton
    global PubConfirmWindow
    global EditLine
    global PubInfoLabel
    global autoLoadQ
    global mp4Gen
    global techEnabled
    global techDistance
    global techVelocity
    global techRadar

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
    mainWindow.setWindowTitle('Fathom Unreal Lighting Tool')
    mainWindow.setMinimumSize(640, 240)

    #style_string = pyqtcss.get_style("dark_blue")
    #mainWindow.setStyleSheet(style_string)

    # Top
    topWindow = QtWidgets.QWidget(parent=mainWindow)
    topLayout = QtWidgets.QHBoxLayout()
    seqComboBox = QtWidgets.QComboBox(parent=topWindow)
    seqComboBox.addItems(list(seqList.keys()))
    usersComboBox = QtWidgets.QComboBox(parent=topWindow)
    usersComboBox.addItems(list(users.keys()))

    # Get our sequence from the working dir
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    sl = list(seqList.keys())
    seqComboBox.setCurrentIndex(sl.index(tokens[4]))
    seqComboBox.currentIndexChanged.connect(fillMidWindow)

    selectAllButton = QtWidgets.QPushButton('Select All', parent=mainWindow)
    selectAllButton.clicked.connect(selectAll)
    defaultButton = QtWidgets.QPushButton('Create Lighting/FX Defaults', parent=topWindow)
    defaultButton.clicked.connect(createDefaults)
    publishLightButton = QtWidgets.QPushButton('Publish Light', parent=topWindow)
    publishLightButton.clicked.connect(doPublishLight)
    publishFXButton = QtWidgets.QPushButton('Publish FX', parent=topWindow)
    publishFXButton.clicked.connect(doPublishFX)

    topLayout.addWidget(seqComboBox)
    topLayout.addWidget(usersComboBox)
    topLayout.addWidget(selectAllButton)
    topLayout.addWidget(defaultButton)
    topLayout.addWidget(publishLightButton)
    topLayout.addWidget(publishFXButton)

    topWindow.setLayout(topLayout)

    # Mid
    # midWindow = QtWidgets.QListWidget(parent=mainWindow)
    # midWindow.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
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

    # Bottom
    bottomWindow = QtWidgets.QWidget(parent=mainWindow)
    bottomLayout = QtWidgets.QHBoxLayout()

    renderToNewVers = QtWidgets.QCheckBox('Render to New Vers', parent=bottomWindow)
    renderToNewVers.setChecked(True)


    renderBTY = QtWidgets.QCheckBox('Render Beauty', parent=bottomWindow)
    renderBTY.setChecked(True)
    renderFX = QtWidgets.QCheckBox('Render FX', parent=bottomWindow)
    renderFX.setChecked(False)
    renderAOVMV = QtWidgets.QCheckBox('Render AOV/MV', parent=bottomWindow)
    renderAOVMV.setChecked(False)

    bottomLayout.addWidget(renderToNewVers)
    bottomLayout.addWidget(renderBTY)
    bottomLayout.addWidget(renderFX)
    bottomLayout.addWidget(renderAOVMV)
    bottomWindow.setLayout(bottomLayout)

    techVisBottomWindow = QtWidgets.QWidget(parent=mainWindow)
    techVisBottomLayout = QtWidgets.QHBoxLayout()
    techEnabled = QtWidgets.QCheckBox('Enable Tech Vis', parent=techVisBottomWindow)
    techEnabled.setChecked(True)

    techDistance = QtWidgets.QCheckBox('Distance to Camera', parent=techVisBottomWindow)
    techDistance.setChecked(False)
    techVelocity = QtWidgets.QCheckBox('Actor Velocity', parent=techVisBottomWindow)
    techVelocity.setChecked(False)
    techRadar = QtWidgets.QCheckBox("Bird's Eye Overlay", parent=techVisBottomWindow)
    techRadar.setChecked(False)

    techVisBottomLayout.addWidget(techEnabled)
    techVisBottomLayout.addWidget(techDistance)
    techVisBottomLayout.addWidget(techVelocity)
    techVisBottomLayout.addWidget(techRadar)
    techVisBottomWindow.setLayout(techVisBottomLayout)



    moreBottomWindow = QtWidgets.QWidget(parent=mainWindow)
    moreBottomLayout = QtWidgets.QHBoxLayout()

    autoLoadQ = QtWidgets.QCheckBox('Auto load Render Queue', parent=moreBottomWindow)
    autoLoadQ.setChecked(True)
    mp4Gen = QtWidgets.QCheckBox('Generate Anim MP4 from BTY', parent=moreBottomWindow)
    mp4Gen.setChecked(True)
    renderButton = QtWidgets.QPushButton('Render Shots', parent=moreBottomWindow)
    renderButton.clicked.connect(renderShots)

    moreBottomLayout.addWidget(autoLoadQ)
    moreBottomLayout.addWidget(mp4Gen)
    moreBottomLayout.addWidget(renderButton)
    moreBottomWindow.setLayout(moreBottomLayout)

    InfoLabel = QtWidgets.QLabel(parent=mainWindow)

    fillMidWindow()
    mainLayout.addWidget(topWindow)
    mainLayout.addWidget(midWindow)
    mainLayout.addWidget(bottomWindow)
    mainLayout.addWidget(techVisBottomWindow)
    mainLayout.addWidget(moreBottomWindow)
    mainLayout.addWidget(InfoLabel)
    mainWindow.setLayout(mainLayout)
    mainWindow.show()

    # Create the confirm and description window
    PubConfirmWindow = QtWidgets.QWidget()
    PubConfirmWindow.setWindowTitle('Furiosa Publish Confirm')
    PubConfirmWindow.setMinimumSize(640, 240)
    PubConfirmAnim = QtWidgets.QVBoxLayout()

    EditLabel = QtWidgets.QLabel('Description:', parent=PubConfirmWindow)
    EditLine = QtWidgets.QLineEdit(parent=PubConfirmWindow)
    PubInfoLabel = QtWidgets.QLabel(parent=PubConfirmWindow)
    confirmButton = QtWidgets.QPushButton('Confirm', parent=PubConfirmWindow)
    confirmButton.clicked.connect(publishLight)

    PubConfirmAnim.addWidget(EditLabel)
    PubConfirmAnim.addWidget(EditLine)
    PubConfirmAnim.addWidget(PubInfoLabel)
    PubConfirmAnim.addWidget(confirmButton)
    PubConfirmWindow.setLayout(PubConfirmAnim)


    return

def runMe():
    loadJsons()

    # Build the GUI to select the version of the layout to import

    setupGUI()
    return
