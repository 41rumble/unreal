from PySide6 import QtWidgets, QtGui, QtCore
import json
import os, sys, shutil, time
import subprocess
import unreal
import f_ShortCutTarget, f_unrealUtils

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

import f_FrameLayout
import f_unrealUtils


diskToType = {'chr': 'Character', 'prp': 'Prop', 'set': 'Set', 'env': 'Environment', 'vhl': 'Vehicle',
              'wep': 'Weapon', 'hdr': 'HDR', 'shd': 'Shader', 'veg': 'Vegetation'}
typeToDisk = {'Character': 'chr', 'Prop': 'prp', 'Set': 'set', 'Environment': 'env', 'Vehicle': 'vhl',
              'Weapon': 'wep', 'HDR': 'hdr', 'Shader': 'shd', 'Vegetation': 'veg'}

inShotAssets = {}
inShotAssetsWidgets = {}

# initialize in shot assets
for type in list(typeToDisk.keys())[:-2]:
    inShotAssets[type] = []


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
        'dataArea'] + '/sequenceVersions.json'
    with open(shotVersionsJsonPath, 'r') as f:
        jsonString = f.read()
    shotVersions = json.loads(jsonString)

    return

# Import the uassets by reading them from disk, set to the right layout level and subsequencer.
# Need a GUI that allows the user to select the environment being edited, shows all the assets in the environment, and allows the adding of assets to the environment.
def TypeSelectionChanged() :
    global AssetTypeBox
    global CatsTypeBox
    global leftAssetList
    global bottomWindow
    leftAssetList.clear()
    type = AssetTypeBox.currentText()

    catsList = typesAndCats[type]
    # get all the cats from the asset
    #cats = assetsByType[type]
    CatsTypeBox.clear()
    CatsTypeBox.addItems(catsList)

    return()

def CatsSelectionChanged() :
    global AssetTypeBox
    global CatsTypeBox
    global leftAssetList
    global bottomWindow
    leftAssetList.clear()
    type = AssetTypeBox.currentText()
    category = CatsTypeBox.currentText()

    bottomWindow.clear()
    try:
        assetNames = []
        assetIDs = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
                assetIDs.append(a)

        for asset, id in zip(assetNames, assetIDs):
            unrealVersion = assetVersions[id]['unreal']
            if len(unrealVersion) > 0:
                unrealVersion = str(list(unrealVersion.keys())[-1])
            else:
                unrealVersion = 'Nil'
            assetStr = asset.ljust(35) + unrealVersion
            leftAssetList.addItem(assetStr)
    except:
        bottomWindow.setText("No such category in selected type")

def rightSelectionChanged(item):
    # clear the selection in all the other widgets
    # what a dumb way to do it as we can't get the parent of the listWidgetItem
    global selectedWidgets
    global selectedTypeWidget
    global selectedType
    selectedWidgets = []
    selectedTypeWidget = None
    selectedType = None
    global selItems

    for type in list(inShotAssetsWidgets.keys()) :
        #print(type)
        assetLW = inShotAssetsWidgets[type].itemAt(0).widget()
        items = [assetLW.item(x) for x in range(assetLW.count())]
        if item in items:
            # found our selection, select the same item in maya
            selItems = assetLW.selectedItems()
            selectedTypeWidget = assetLW
            selectedType = type
            selList = []
            for sel in selItems:
                selList.append(sel.text().split()[0])
                selectedWidgets.append(sel)
            # TODO:// do we do something in Unreal when the object is selected? - nah
            #cmds.select(selList)
            continue
        else:
            assetLW.clearSelection()


def refreshAssets():
    global typeToDisk
    global inShotAssetsWidgets
    global inShotAssets
    global bottomWindow
    global shotsBox
    global shotList
    global lmbSeq
    global selectedWidgets
    selectedWidgets = [] #clear right side selected widgets

    bottomWindow.clear()
    errorStr = ''
    for type in list(inShotAssets.keys()): # empty out the inShotAssets dict
        inShotAssets[type] = []  # initialize this
        inShotAssetsWidgets[type].itemAt(0).widget().clear() # Clear the widget

    shot = shotsBox.currentText()
    seq = shot[0:3]
    returnVal = f_unrealUtils.createAndSetLevel(seq, shot, 'lmb') # Set the limbo level
    if returnVal != 0:
        bottomWindow.setText('Limbo level for shot ' + shot + ' not found')
        return
    # Find the limbo sequencer for the selected shot
    shotStart = shotList[seq][shot]['head_in']
    shotEnd = shotList[seq][shot]['tail_out']
    lmbSeq = f_unrealUtils.loadSequencer(showVars['showName'], showVars['shotArea'], seq, shot, 'lmb', shotStart,
                                         shotEnd, shotList)
    # Get all the tracks in the sequencer to get a list of all the assets
    allObj = lmbSeq.get_possessables()

    for bID in allObj:
        assetPath = (str(bID.get_possessed_object_class()).split()[1])
        tokens = assetPath.split('/')
        type = tokens[4]
        category = tokens[5]
        assetName = tokens[6]
        # Find the instance name and replace parentNode with instance name
        instanceName = bID.get_name()
        # Get the current version by looking at the blueprint
        currVersion = f_unrealUtils.getBPComponentVersion(instanceName)
        #currVersion = f_unrealUtils.getBPVersion(str(assetPath.split('.')[0])[1:]) # don't need the full name
        pubVersion = getPubVersion(type, category, assetName, 'unreal')
        assetStr = instanceName.ljust(60) + currVersion.ljust(5) + pubVersion
        # Need to get the asset into the inShotAssets[type] array and the string into the widget
        inShotAssets[diskToType[type]].append(instanceName)
        inShotAssetsWidgets[diskToType[type]].itemAt(0).widget().addItem(assetStr)

    bottomWindow.setText(errorStr)

    for type in list(inShotAssets.keys()):  # If empty set collapsed
        if len(inShotAssets[type]) == 0:
            inShotAssetsWidgets[type].setCollapsed()

    return

def getShots():
    shotsList = []
    # Get a list of shots in the current game directory
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]
    project_dir = '/'.join(tokens[0:-1])
    gameFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq
    if os.path.exists(gameFolderPath):
        dirContents = os.listdir(gameFolderPath)
        for d in dirContents:
            if d.startswith(seq) and len(d) == 8:
                shotsList.append(d)
    else:
        print ('Not shots found in: ' + gameFolderPath + ' nothing can be added')

    return shotsList


def addAssets():
    global leftAssetList
    global bottomWindow
    global inShotAssets
    global shotsBox
    global shotList

    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]
    project_dir = '/'.join(tokens[0:-1])
    shot = shotsBox.currentText()
    assetFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['assetArea'] + '/'
    shotFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq

    shotStart = shotList[seq][shot]['head_in']
    shotEnd = shotList[seq][shot]['tail_out']

    outText = ""
    bottomWindow.clear()  # clear text feedback area
    selection = leftAssetList.selectedItems()
    type = AssetTypeBox.currentText()
    category = CatsTypeBox.currentText()

    asset_util = unreal.EditorAssetLibrary()
    if len(selection) == 0: # early termination
        return

    # First expand the right list for this type, if not expanded
    rightBox = inShotAssetsWidgets[type]
    if rightBox._is_collapsed:
        rightBox.toggleCollapsed()

    # Set to the right level
    f_unrealUtils.setCurrentLevel(seq, shot, 'lmb')

    # Create the sequencer object if it doesn't exist
    lmbSeq = f_unrealUtils.loadSequencer(showVars['showName'], showVars['shotArea'], seq, shot, 'lmb', shotStart, shotEnd, shotList)

    for asset in selection:
        tmpList = asset.text().split()
        assetName = tmpList[0]
        unrealVersion = tmpList[1]
        if unrealVersion == '000' or unrealVersion == 'Nil':
            outText += 'This asset does not have a published version: ' + asset.text() + '\n'
            continue
        currentVersions = []
        # Then check if the asset has been imported
        uAssetPath = '/Game/' + showVars['showName'] + '/assets/' + typeToDisk[type] + '/' + category + '/' + assetName
        uAssets = unreal.EditorAssetLibrary.list_assets(uAssetPath, recursive=False, include_folder=True)
        for idx in range(len(uAssets)): # Get current version from directory
            if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
                tmpToken = uAssets[idx].split('/')[-2]
                if tmpToken.isnumeric() and len(tmpToken) == 3: # this is a version dir
                    currentVersions.append(tmpToken)
        currentVersions.sort()

        dstPath = assetFolderPath + '/' + typeToDisk[type] + '/' + category + '/' + assetName
        if unrealVersion not in currentVersions: # Copy new version over if not already there
            srcPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + typeToDisk[
                type] + '/' + category + '/' + \
                      assetName + '/unreal/' + str(unrealVersion)

            # Import it if it hasn't been.
            if os.path.exists(srcPath):
                outText += 'Importing into: ' + dstPath + '\n'

                if not asset_util.does_directory_exist(uAssetPath):  # This is a simple copy operation
                    # Create the directories
                    asset_util.make_directory(uAssetPath)
                    asset_util.make_directory(uAssetPath + '/' + unrealVersion)

                shutil.copytree(srcPath, dstPath + '/' + unrealVersion, symlinks=False, ignore=None,
                                ignore_dangling_symlinks=False,
                                dirs_exist_ok=True)
                asset_registy = unreal.AssetRegistryHelpers.get_asset_registry()
                asset_registy.scan_paths_synchronous([uAssetPath + '/' + unrealVersion],
                                                     force_rescan=True)  # Scan files takes package paths, not dirs
        else:
            outText += 'This version is already imported: ' + asset.text() + '\n'
        #Point the assembly reference to this version - or create it if not there
        bpPath = uAssetPath + '/' + assetName + '_mdl' # Load the blueprint asset
        # Build the mdl path
        bpMdlPath = f_unrealUtils.findMdlPath(uAssetPath + '/' + unrealVersion, assetName)
        if not asset_util.does_asset_exist(bpPath): # Create the asset
            bpAsset = f_unrealUtils.make_blueprint_assembly_reference(assetName + '_mdl', bpMdlPath, uAssetPath)
        else:
            bpAsset = asset_util.load_asset(bpPath)
            f_unrealUtils.setBPInBP(bpAsset, bpMdlPath)# Set the BP in BP
            unreal.BlueprintEditorLibrary.compile_blueprint(bpAsset)
            asset_util.save_asset(bpPath, only_if_is_dirty=False)

        # Next to create the actors and put it into the sequencer
        # Get all actor instances to find the right name
        allActors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
        # Filter and sort the actors with the same name
        likeActorNames = []
        for actor in allActors:
            full_level_name = actor.get_level().get_full_name()
            level_name = full_level_name.split(':')[-2].split('.')[-1]
            actorName = actor.get_actor_label(create_if_none=False)
            if actorName.startswith(assetName + '_mdl') :
                likeActorNames.append(actorName)

        # Create a new actor with the right name in this level
        if len(likeActorNames) > 0:
            likeActorNames.sort()
            newVers = str(int(likeActorNames[-1].split('_')[-1]) + 1).zfill(3)
        else:
            newVers = '001'
        newActorName = assetName + '_mdl_' + newVers
        newActor = unreal.EditorLevelLibrary().spawn_actor_from_object(bpAsset, [0, 0, 0], [0, 0, 0])
        newActor.set_actor_label(newActorName)
        newActor.set_folder_path(shot + '_lmb') # put into shot limbo folder in outliner
        #newActor.set_mobility(unreal.ComponentMobility.MOVABLE) - # not needed for BP assets?

        # Add the tracks to the sequencer
        actorBinding = lmbSeq.add_possessable(newActor)
        transformTrack = actorBinding.add_track(unreal.MovieScene3DTransformTrack)
        transformSection = transformTrack.add_section()
        transformSection.set_range(shotStart, shotEnd)

    # Save sequencer refresh, and save level
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/'
    sequenceAsset = package_path + seq + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/' + 'lmb' + '/'
    sequenceAsset = package_path + shot + '_' + 'lmb' + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
    unreal.EditorLevelLibrary.save_current_level()

    # Update the widgets
    refreshAssets()
    bottomWindow.setText(outText)
    return
def removeAssets():
    global selectedWidgets
    global selectedTypeWidget
    global selectedType

    bottomWindow.clear()

    errorStr = ''
    if selectedWidgets == [] or selectedTypeWidget == None:
        errorStr = 'Nothing selected to remove'
        bottomWindow.setText(errorStr)
        return

    shot = shotsBox.currentText()
    seq = shot[0:3]
    returnVal = f_unrealUtils.createAndSetLevel(seq, shot, 'lmb')  # Set the limbo level
    if returnVal != 0:
        bottomWindow.setText('Limbo level for shot ' + shot + ' not found')
        return
    # Find the limbo sequencer for the selected shot
    shotStart = shotList[seq][shot]['head_in']
    shotEnd = shotList[seq][shot]['tail_out']
    lmbSeq = f_unrealUtils.loadSequencer(showVars['showName'], showVars['shotArea'], seq, shot, 'lmb', shotStart,
                                         shotEnd, shotList)
    # Get all the tracks in the sequencer to get a list of all the assets
    allObj = lmbSeq.get_possessables()
    allActors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()

    for sel in selectedWidgets:
        # Find the actor and the track -
        instanceName = sel.text().split()[0]
        for bID in allObj:
            # Find the instance name and replace parentNode with instance name
            if instanceName == bID.get_name():
                # Delete all the tracks
                tracks = bID.get_tracks()
                for track in tracks:
                    bID.remove_track(track)
                # Delete the binding
                bID.remove()
                break
        # Delete the actor
        for actor in allActors:
            actorName = actor.get_actor_label(create_if_none=False)
            if instanceName == actorName:
                unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(actor)
                break

        # Remove from the instance list
        inShotAssets[selectedType].remove(instanceName)
        # Remove from the widget
        listIndex = selectedTypeWidget.indexFromItem(sel).row()
        selectedTypeWidget.takeItem(listIndex)

    refreshAssets()
    # Save sequencer refresh, and save level
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/'
    sequenceAsset = package_path + seq + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    package_path = '/Game/' + showVars['showName'] + '/' + showVars[
        'shotArea'] + '/' + seq + '/' + shot + '/' + 'lmb' + '/'
    sequenceAsset = package_path + shot + '_' + 'lmb' + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
    unreal.EditorLevelLibrary.save_current_level()
    return
def updateAssets():
    global selectedWidgets
    global selectedTypeWidget
    global selectedType

    # TODO:// Check that instance properties are changed!!! - They are not!
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]
    project_dir = '/'.join(tokens[0:-1])
    assetFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['assetArea'] + '/'

    bottomWindow.clear()
    outText = ''

    errorStr = ''
    if selectedWidgets == [] or selectedTypeWidget == None:
        errorStr = 'Nothing selected to update'
        bottomWindow.setText(errorStr)
        return

    shot = shotsBox.currentText()
    seq = shot[0:3]
    returnVal = f_unrealUtils.createAndSetLevel(seq, shot, 'lmb')  # Set the limbo level
    if returnVal != 0:
        bottomWindow.setText('Limbo level for shot ' + shot + ' not found')
        return
    # Find the limbo sequencer for the selected shot
    shotStart = shotList[seq][shot]['head_in']
    shotEnd = shotList[seq][shot]['tail_out']
    lmbSeq = f_unrealUtils.loadSequencer(showVars['showName'], showVars['shotArea'], seq, shot, 'lmb', shotStart,
                                         shotEnd, shotList)

    # Get all the tracks in the sequencer to get a list of all the assets
    allObj = lmbSeq.get_possessables()

    asset_util = unreal.EditorAssetLibrary()

    allActors = unreal.EditorActorSubsystem().get_all_level_actors()

    for sel in selectedWidgets:
        tokens = sel.text().split()
        instanceName = tokens[0]
        currVersion = tokens[1]
        pubVersion = tokens[2]

        # Check the current version versus latest pub version
        if currVersion != pubVersion: # We can update
            # Find the asset category and type from the sequencer binding object
            for bID in allObj:
                # Find the instance name and replace parentNode with instance name
                if instanceName == bID.get_name():
                    assetPath = (str(bID.get_possessed_object_class()).split()[1])
                    tokens = assetPath.split('/')
                    type = tokens[4]
                    category = tokens[5]
                    assetName = tokens[6]
                    #print('IN HERE!!!    ' + type + '   ' + category + '   ' + assetName)
                    break

            srcPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + \
                      assetName + '/unreal/' + str(pubVersion)
            dstPath = assetFolderPath + '/' + type + '/' + category + '/' + assetName
            uAssetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName
            # Import it if it hasn't been.
            if os.path.exists(srcPath) and not os.path.exists(dstPath):
                outText += 'Importing into: ' + dstPath + '\n'

                if not asset_util.does_directory_exist(uAssetPath):  # This is a simple copy operation
                    # Create the directories
                    asset_util.make_directory(uAssetPath)
                    asset_util.make_directory(uAssetPath + '/' + pubVersion)

                shutil.copytree(srcPath, dstPath + '/' + pubVersion, symlinks=False, ignore=None,
                                ignore_dangling_symlinks=False,
                                dirs_exist_ok=True)
                asset_registy = unreal.AssetRegistryHelpers.get_asset_registry()
                asset_registy.scan_paths_synchronous([uAssetPath + '/' + pubVersion],
                                                     force_rescan=True)  # Scan files takes package paths, not dirs

            # Point the assembly reference to this version - or create it if not there
            bpPath = uAssetPath + '/' + assetName + '_mdl'  # Load the blueprint asset
            # Build the mdl path
            bpMdlPath = f_unrealUtils.findMdlPath(uAssetPath + '/' + pubVersion, assetName)
            if not asset_util.does_asset_exist(bpPath):  # Create the asset
                bpAsset = f_unrealUtils.make_blueprint_assembly_reference(assetName + '_mdl', bpMdlPath, uAssetPath)
            else:
                bpAsset = asset_util.load_asset(bpPath)
                f_unrealUtils.setBPInBP(bpAsset, bpMdlPath)  # Set the BP in BP
                unreal.BlueprintEditorLibrary.compile_blueprint(bpAsset)
                asset_util.save_asset(bpPath, only_if_is_dirty=False)

            # Update the instance BP components
            for actor in allActors:
                if actor.get_actor_label() == instanceName:
                    actor.set_folder_path(shot + '_lmb')
                    break

            ## Super Important code to update instance components!! It works!! holy shit that was hard to figure out
            tmpRig = asset_util.load_asset(bpMdlPath)
            bp_component = actor.get_editor_property('root_component')
            bp_class = unreal.load_object(None, tmpRig.generated_class().get_path_name())
            bp_component.set_child_actor_class(bp_class)
            # finally get the default object, which is the object from which we can call a function or modify a property - not used
            # bp_cdo = unreal.get_default_object(bp_class)
            ####
    refreshAssets()
    # Save sequencer refresh, and save level
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/'
    sequenceAsset = package_path + seq + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    package_path = '/Game/' + showVars['showName'] + '/' + showVars[
        'shotArea'] + '/' + seq + '/' + shot + '/' + 'lmb' + '/'
    sequenceAsset = package_path + shot + '_' + 'lmb' + '_SEQ'
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=True)
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
    unreal.EditorLevelLibrary.save_current_level()
    bottomWindow.setText(outText)
    return

def getPubVersion(type, category, assetName, dept) :
    global typeToDisk
    unrealPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName + '/' + dept + '/000'
    #print (unrealPath)
    targetVersion = f_ShortCutTarget.returnTarget(unrealPath)

    return targetVersion
def setupGUI() :
    global mainWindow
    global leftWindow
    global midWindow
    global rightWindow
    global leftAssetList
    global typesList
    global typesAndCats
    global AssetTypeBox
    global CatsTypeBox
    global inShotAssets
    global inShotAssetsWidgets
    global bottomWindow
    global shotsBox

    #app = QtWidgets.QApplication(sys.argv)
    app = None
    if not QtWidgets.QApplication.instance():
        app = QtWidgets.QApplication(sys.argv)

    fixedFont = QtGui.QFont()
    fixedFont.setFamily('Courier')
    fixedFont.setFixedPitch(True)
    fixedFont.setStyleHint(QtGui.QFont.Monospace)

    mainWindow = QtWidgets.QWidget()
    mainWindow.setFont(fixedFont)
    mainLayout = QtWidgets.QVBoxLayout()

    style_string = pyqtcss.get_style("dark_blue")
    mainWindow.setStyleSheet(style_string)

    mainWindow.setWindowTitle('Fathom Unreal Limbo Builder')
    mainWindow.setMinimumSize(640, 800)
    mainWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)

    shotsBox = QtWidgets.QComboBox(parent=mainWindow)
    shotsList = getShots()
    shotsBox.addItems(shotsList)
    topWindow = QtWidgets.QWidget(parent=mainWindow)
    topLayout = QtWidgets.QHBoxLayout()

    leftWindow = QtWidgets.QWidget(parent=mainWindow)
    leftLayout = QtWidgets.QVBoxLayout()
    perItemWidget = QtWidgets.QWidget()
    perItemLayout = QtWidgets.QHBoxLayout()
    AssetTypeBox = QtWidgets.QComboBox(parent=leftWindow)
    AssetTypeBox.addItems(typesList)
    CatsTypeBox = QtWidgets.QComboBox(parent=leftWindow)
    catsList = typesAndCats[typesList[0]]
    CatsTypeBox.addItems(catsList)
    AssetTypeBox.currentIndexChanged.connect(TypeSelectionChanged)
    CatsTypeBox.currentIndexChanged.connect(CatsSelectionChanged)
    perItemLayout.addWidget(AssetTypeBox)
    perItemLayout.addWidget(CatsTypeBox)
    perItemWidget.setLayout(perItemLayout)
    labelStr = 'Asset Name'.ljust(30) + 'Pub Unreal Vers'
    assetLabel = QtWidgets.QLabel(labelStr, parent=leftWindow)
    leftAssetList = QtWidgets.QListWidget(parent=leftWindow)
    leftAssetList.setFont(fixedFont)
    leftAssetList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
    leftLayout.addWidget(shotsBox)
    leftLayout.addWidget(perItemWidget)
    leftLayout.addWidget(assetLabel)
    leftLayout.addWidget(leftAssetList)
    leftWindow.setLayout(leftLayout)

    midWindow = QtWidgets.QWidget(parent=mainWindow)
    midLayout = QtWidgets.QVBoxLayout()
    addButton = QtWidgets.QPushButton('Add', parent=midWindow)
    removeButton = QtWidgets.QPushButton('Remove', parent=midWindow)
    refreshButton = QtWidgets.QPushButton('Refresh', parent=midWindow)
    updateButton = QtWidgets.QPushButton('Update', parent=midWindow)

    addButton.clicked.connect(addAssets)
    removeButton.clicked.connect(removeAssets)
    refreshButton.clicked.connect(refreshAssets)
    updateButton.clicked.connect(updateAssets)
    midLayout.addWidget(addButton)
    midLayout.addWidget(removeButton)
    midLayout.addWidget(refreshButton)
    midLayout.addWidget(updateButton)
    midWindow.setLayout(midLayout)

    rightWindow = QtWidgets.QWidget(parent=mainWindow)
    rightWindow.setMinimumSize(640, 720)
    rightLayout = QtWidgets.QVBoxLayout()
    for type in list(inShotAssets.keys()):
        inShotAssets[type] = [] # initialize this
        titleStr = type.ljust(39) + 'Cur'.ljust(5) + 'Pub'
        inShotAssetsWidgets[type] = f_FrameLayout.FrameLayout(parent=rightWindow, title=titleStr)
        assetList = QtWidgets.QListWidget()
        assetList.itemClicked.connect(rightSelectionChanged) # TODO:// May not need in Unreal
        assetList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        inShotAssetsWidgets[type].addWidget(assetList)
        rightLayout.addWidget(inShotAssetsWidgets[type])
    rightWindow.setLayout(rightLayout)

    topLayout.addWidget(leftWindow)
    topLayout.addWidget(midWindow)
    topLayout.addWidget(rightWindow)
    topWindow.setLayout(topLayout)

    bottomWindow = QtWidgets.QLabel(parent=mainWindow)
    mainLayout.addWidget(topWindow)
    mainLayout.addWidget(bottomWindow)
    mainWindow.setLayout(mainLayout)

    shotsBox.currentIndexChanged.connect(refreshAssets)
    TypeSelectionChanged()
    refreshAssets()
    mainWindow.show()

    #sys.exit(app.exec_())
    return

def runMe():
    loadJsons()

    setupGUI()

    return