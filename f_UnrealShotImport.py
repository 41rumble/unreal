import unreal
import f_ShortCutTarget, f_unrealUtils
import json, os, sys, shutil
from PySide6 import QtWidgets, QtGui, QtCore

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

def getPubVersion(type, category, assetName, dept) :
    global typeToDisk
    unrealPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName + '/' + dept + '/000'
    print (unrealPath)
    targetVersion = f_ShortCutTarget.returnTarget(unrealPath)
    print(targetVersion)
    return targetVersion

def buildEnvInstances(manifest, shot):
    global bottomWindow
    global autoUpdate

    outText = bottomWindow.text()
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]
    project_dir = '/'.join(tokens[0:-1])
    assetFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['assetArea'] + '/'
    asset_util = unreal.EditorAssetLibrary()

    # Get all existing actors/instances
    allActors = unreal.EditorActorSubsystem().get_all_level_actors()
    actorNames = []
    for actor in allActors:
        actorNames.append(actor.get_actor_label(create_if_none=False))

    shotTokens = shot.split('_')
    zeroShot =  shotTokens[0] + '_0000'
    # For each environment in the manifest
    for actor in list(manifest.keys()):
        assetType = manifest[actor]['assetType']
        assetCategory = manifest[actor]['assetCategory']
        if assetType == 'env':
            envName = actor
            envMani = manifest[actor]['envMani']

            # First check and build the level
            f_unrealUtils.createAndSetEnvLevel(seq, zeroShot, envName)
            # Go through our manifest and start creating the env actors
            for asset in list(envMani.keys()):
                if asset == envName: #if it's the actual environment entry or already made, skip
                    continue
                assetType = envMani[asset]['assetType']
                assetCategory = envMani[asset]['assetCategory']
                assetName = asset.split('_')[-2] # middle token is the asset name
                print(assetName)

                unrealVersion = getPubVersion(assetType, assetCategory, assetName, 'unreal')
                if unrealVersion == '000' or unrealVersion == 'Nil':
                    outText += 'This asset does not have a published version: ' + assetName + '\n'
                    continue
                    # Then check if the asset has been imported
                uAssetPath = '/Game/' + showVars[
                    'showName'] + '/assets/' + assetType + '/' + assetCategory + '/' + assetName
                # Point the assembly reference to this version - or create it if not there
                bpPath = uAssetPath + '/' + assetName + '_mdl'  # Load the blueprint asset

                # Importing the asset if necessary
                # =============== Import the asset if not already there ============================
                # First get the latest published unreal asset bundle version
                currentVersions = []

                uAssets = unreal.EditorAssetLibrary.list_assets(uAssetPath, recursive=False, include_folder=True)
                for idx in range(len(uAssets)):  # Get current version from directory
                    if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
                        tmpToken = uAssets[idx].split('/')[-2]
                        if tmpToken.isnumeric() and len(tmpToken) == 3:  # this is a version dir
                            currentVersions.append(tmpToken)
                currentVersions.sort()
                # If not the same, then copy over the new version - if update asset flags asset is checked
                dstPath = assetFolderPath + '/' + assetType + '/' + assetCategory + '/' + assetName
                if (unrealVersion not in currentVersions and autoUpdate.isChecked()) or currentVersions == []:  # Copy new version over if not already there
                    srcPath = productionArea + '/' + showVars[
                        'showName'] + '/pub/assets' + '/' + assetType + '/' + assetCategory + '/' + \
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
                    outText += 'This version is already imported or AutoUpdate not on: ' + assetName + '\n'
                # Add mdl BP logic even if latest AB is present
                # Build the mdl path
                print("Unreal Version: " + unrealVersion)
                print("assetName: " + assetName)
                bpMdlPath = f_unrealUtils.findMdlPath(uAssetPath + '/' + unrealVersion, assetName)

                if not asset_util.does_asset_exist(bpPath):  # Create the asset
                    bpAsset = f_unrealUtils.make_blueprint_assembly_reference(assetName + '_mdl', bpMdlPath, uAssetPath)
                elif asset not in actorNames: # Only redo the BP if actor is not there
                    bpAsset = asset_util.load_asset(bpPath)
                    f_unrealUtils.setBPInBP(bpAsset, bpMdlPath)  # Set the BP in BP
                    unreal.BlueprintEditorLibrary.compile_blueprint(bpAsset)
                    asset_util.save_asset(bpPath, only_if_is_dirty=False)
                # ========================= End Asset Import ==================================

                if asset in actorNames: # if actor is already there, store the actor in the mani
                    ## Super Important code to update instance components!! It works!! holy shit that was hard to figure out
                    tmpRig = asset_util.load_asset(bpMdlPath)
                    bp_component = allActors[actorNames.index(asset)].get_editor_property('root_component')
                    bp_class = unreal.load_object(None, tmpRig.generated_class().get_path_name())
                    bp_component.set_child_actor_class(bp_class)
                    # finally get the default object, which is the object from which we can call a function or modify a property - not used
                    # bp_cdo = unreal.get_default_object(bp_class)
                    ####
                    newActor = allActors[actorNames.index(asset)]
                    manifest[envName]['envMani'][asset]['actor'] = allActors[actorNames.index(asset)]
                else:
                    # Load the BP
                    # objPath = '/Game/'  + showVars['showName'] + '/assets/' + assetType + '/' + assetCategory + '/' + assetName + '/rig/' + assetName
                    if asset_util.does_asset_exist(bpPath):  # only create it if the object exists
                        obj = unreal.load_object(name=bpPath, outer=None)
                        # Make it movable
                        newActor = unreal.EditorLevelLibrary().spawn_actor_from_object(obj, [0, 0, 0], [0, 0, 0])
                        #newActor.set_mobility(unreal.ComponentMobility.MOVABLE) # Not needed for a BP assets?
                        newActor.set_actor_label(asset)
                        manifest[envName]['envMani'][asset]['actor'] = newActor
                    else:
                        outText += '!!!WARNING!!! Asset ' + assetName + ' does not have a mdl BP'

                # Get the Unreal transforms out of the manifest and set onto the actor
                unrealTranslate = manifest[envName]['envMani'][asset]['unrealTranslate']
                unrealRotate = manifest[envName]['envMani'][asset]['unrealRotate']
                unrealScale = manifest[envName]['envMani'][asset]['unrealScale']
                uT = unreal.Vector(unrealTranslate[0], unrealTranslate[1], unrealTranslate[2])
                uR = unreal.Rotator(unrealRotate[0], unrealRotate[1], unrealRotate[2])
                uS = unreal.Vector(unrealScale[0], unrealScale[1], unrealScale[2])
                newActor.set_actor_location(uT, sweep=False, teleport=True)
                newActor.set_actor_rotation(uR, teleport_physics=True)
                newActor.set_actor_scale3d(uS)

                # Put the actor into a folder
                newActor.set_folder_path(envName)
    bottomWindow.setText(outText)
    return manifest

def buildAnimInstances(manifest, shot):
    global bottomWindow
    global autoUpdate

    outText = bottomWindow.text()

    # Go through our manifest and start creating the anim actors
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]
    project_dir = '/'.join(tokens[0:-1])
    assetFolderPath = project_dir + '/Content/' + showVars['showName'] + '/' + showVars['assetArea'] + '/'
    asset_util = unreal.EditorAssetLibrary()
    allActors = unreal.EditorActorSubsystem().get_all_level_actors()
    actorNames = []
    for actor in allActors:
        actorNames.append(actor.get_actor_label(create_if_none=False))
    for actor in list(manifest.keys()):
        actorName = actor + '_' + shot
        assetType = manifest[actor]['assetType']
        assetCategory = manifest[actor]['assetCategory']
        assetName = actor.split('_')[0]
        unrealVersion = getPubVersion(assetType, assetCategory, assetName, 'unreal')
        if unrealVersion == '000' or unrealVersion == 'Nil':
            outText += 'This asset does not have a published version: ' + assetName + '\n'
            continue
            # Then check if the asset has been imported
        uAssetPath = '/Game/' + showVars['showName'] + '/assets/' + assetType + '/' + assetCategory + '/' + assetName

        if assetType != 'env':  # Only create the instance if not already there and is not an environment
            # =============== Import the asset if not already there ============================
            # First get the latest published unreal asset bundle version
            currentVersions = []

            uAssets = unreal.EditorAssetLibrary.list_assets(uAssetPath, recursive=False, include_folder=True)
            for idx in range(len(uAssets)):  # Get current version from directory
                if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
                    tmpToken = uAssets[idx].split('/')[-2]
                    if tmpToken.isnumeric() and len(tmpToken) == 3:  # this is a version dir
                        currentVersions.append(tmpToken)
            currentVersions.sort()
            # If not the same, then copy over the new version - if update asset flags asset is checked
            dstPath = assetFolderPath + '/' + assetType + '/' + assetCategory + '/' + assetName
            if (unrealVersion not in currentVersions and autoUpdate.isChecked()) or currentVersions == []:  # Copy new version over if not already there
                srcPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + assetType + '/' + assetCategory + '/' + \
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
                outText += 'This version is already imported or Auto Update not checked: ' + assetName + '\n'
            # Add rig BP logic even if latest AB is present

            # Point the assembly reference to this version - or create it if not there
            bpPath = uAssetPath + '/' + assetName + '_rig'  # Load the blueprint asset
            # Build the rig path
            bpRigPath = f_unrealUtils.findRigPath(uAssetPath + '/' + unrealVersion, assetName)

            # stick the skeletal mesh path in here !!
            skeletalPath = '/'.join(bpRigPath.split('/')[0:-2])  # all but the last ass path part
            skeletalPath += '/' + assetName + '_Skeleton'
            manifest[actor]['skeletalMesh'] = skeletalPath

            if not asset_util.does_asset_exist(bpPath):  # Create the asset
                bpAsset = f_unrealUtils.make_blueprint_assembly_reference(assetName + '_rig', bpRigPath, uAssetPath)
            elif actorName not in actorNames: # Only redo the BP if actor is not there
                bpAsset = asset_util.load_asset(bpPath)
                f_unrealUtils.setBPInBP(bpAsset, bpRigPath)  # Set the BP in BP
                unreal.BlueprintEditorLibrary.compile_blueprint(bpAsset)
                asset_util.save_asset(bpPath, only_if_is_dirty=False)
            # ========================= End Asset Import ==================================

            # Load the BP
            #objPath = '/Game/'  + showVars['showName'] + '/assets/' + assetType + '/' + assetCategory + '/' + assetName + '/rig/' + assetName
            if actorName in actorNames:
                ## Super Important code to update instance components!! It works!! holy shit that was hard to figure out
                tmpRig = asset_util.load_asset(bpRigPath)
                bp_component = allActors[actorNames.index(actorName)].get_editor_property('root_component')
                bp_class = unreal.load_object(None, tmpRig.generated_class().get_path_name())
                bp_component.set_child_actor_class(bp_class)
                # finally get the default object, which is the object from which we can call a function or modify a property - not used
                #bp_cdo = unreal.get_default_object(bp_class)
                ####
                manifest[actor]['skeletalMesh'] = skeletalPath
                # Load the actor and put into the manifest
                manifest[actor]['actor'] = allActors[actorNames.index(actorName)]
                newActor = allActors[actorNames.index(actorName)]
            else:
                if asset_util.does_asset_exist(bpPath):  # only create it if the object exists
                    print("LOOOOKIE HERE!!!!  " + bpPath)
                    obj = unreal.load_object(name=bpPath, outer=None)
                    # Make it movable
                    newActor = unreal.EditorLevelLibrary().spawn_actor_from_object(obj, [0, 0, 0], [0, 0, 0])
                    #newActor.set_mobility(unreal.ComponentMobility.MOVABLE) # skeletal mesh actor has no mobility component
                    newActor.set_actor_label(actorName)
                    manifest[actor]['actor'] = newActor
                else:
                    outText += '!!!WARNING!!! Asset ' + assetName + ' does not have a rig BP'

            # Move actor to anm folder
            newActor.set_folder_path(shot + '_anm')
    bottomWindow.setText(outText)
    return manifest


def loadSequencer(seq, shot, manifest, vers):
    global shotList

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
    package_path = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot
    animFolder = None
    envFolder = None
    sequenceAsset = package_path + '/' + shot + '_SEQ'
    if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
        #print(sequenceAsset)
        sequence = unreal.load_asset(sequenceAsset)
        unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(sequence)
        folders = sequence.get_root_folders_in_sequence()
        foundAnimFolder = False
        foundEnvFolder = False
        for folder in folders:  # Find the Anim folder
            if folder.get_folder_name() == 'Anim':
                animFolder = folder
                foundAnimFolder = True
            if folder.get_folder_name() == 'Env':
                envFolder = folder
                foundEnvFolder = True
        if not foundAnimFolder:
            # add an anim folder
            animFolder = sequence.add_root_folder_to_sequence('Anim')
            animFolder.set_folder_color(unreal.Color(b=140, g=71, r=232, a=255))
        if not foundEnvFolder:
            # add an env folder
            envFolder = sequence.add_root_folder_to_sequence('Env')
            envFolder.set_folder_color(unreal.Color(b=55, g=255, r=55, a=255))
    else:
        sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(shot + '_SEQ', package_path,
                                                                           unreal.LevelSequence,
                                                                           unreal.LevelSequenceFactoryNew())
        sequence.set_display_rate(frame_rate)
        # add an anim folder
        animFolder = sequence.add_root_folder_to_sequence('Anim')
        animFolder.set_folder_color(unreal.Color(b=140, g=71, r=232, a=255))
        # add an env folder
        envFolder = sequence.add_root_folder_to_sequence('Env')
        envFolder.set_folder_color(unreal.Color(b=55, g=255, r=55, a=255))

    # Set to SG range
    sequence.set_playback_start(animStart)
    sequence.set_playback_end(animStop)
    sequence.set_view_range_start(animStart/24)
    sequence.set_view_range_end(animStop/24)
    sequence.set_work_range_start(animStart/24)
    sequence.set_work_range_end(animStop/24)

    # Add all the actors to that sequence
    childFolders = animFolder.get_child_folders() # We are going to create folders per anim instance instead of actor tracks - because we can't figure out how to add BP component track via python - boo!
    childFolderNamesDict = {}

    for c in childFolders: # put the folders into a dict for easier retrieval
        childFolderNamesDict[str(c.get_folder_name())] = c
    print (childFolderNamesDict)
    for actor in list(manifest.keys()):
        if manifest[actor]['assetType'] == 'env': # We'll handle the environments differently - maybe
            for env in list(manifest[actor]['animEnvMani'].keys()):
                if env == actor or 'actor' not in list(manifest[actor]['envMani'][env].keys()): # if it's the actual environment entry or doesn't have an actor instance
                    continue
                #print ('ENV: ' + env)
                # Get the fbx path for each env !!
                fbxPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars[
                    'shotArea'] + '/' + seq + '/' + shot + '/anm/' + vers + '/' + env + '_' + shot + '.fbx'
                # Put in the bindings - create a transform track !!
                # Need to check if that actor already exists in the sequence
                envBinding = sequence.find_binding_by_name(env)

                trans_track = None
                tracks = envBinding.get_tracks()
                for track in tracks:
                    #print(str(track.get_display_name()))
                    if str(track.get_display_name()) == 'Transform' or str(track.get_display_name()) == 'offset_conversion':
                        envBinding.remove_track(track)

                # Finding existing tracks and section
                if (len(tracks) == 0):  # Only create the track if it's not already there
                    envBinding = sequence.add_possessable(manifest[actor]['envMani'][env]['actor'])
                    envFolder.add_child_object_binding(envBinding)

                anotherTransformTrack = envBinding.add_track(unreal.MovieScene3DTransformTrack)
                # add additive transform track and set -90 x rotate
                additiveTransformTrack = envBinding.add_track(unreal.MovieScene3DTransformTrack)
                additiveTransformTrack.set_color_tint(unreal.Color(b=16, g=16, r=64, a=64))
                additiveTransformTrack.set_display_name('offset_conversion')
                transformSection = additiveTransformTrack.add_section()
                transformSection.set_range(0, 100000)
                transformSection.set_blend_type(unreal.MovieSceneBlendType.ADDITIVE)
                allChannels = transformSection.get_all_channels()
                allChannels[3].set_default(-90.0)
                transformSection.set_is_locked(True)

                # Load the fbx to each transform track !!
                doTranformFBXImport([envBinding], sequence, fbxPath)


        else:
            fbxPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars['shotArea'] + '/' + seq + '/' + shot + '/anm/' + vers + '/' + actor + '_' + shot + '.fbx'

            actorName = actor + '_' + shot
            assetName = actor.split('_')[0]
            anim_track = None
            # Need to check if that actor already exists in the sequence
            print(actorName)
            if 'actor' in list(manifest[actor].keys()):  # Maybe an asset doesn't have any actor instances because it wasn't imported successfully
                childActors = manifest[actor]['actor'].get_attached_actors()
                childActor = childActors[0]
                if actorName in list(childFolderNamesDict.keys()) :
                    bindings = childFolderNamesDict[actorName].get_child_object_bindings()
                    childFolderNamesDict[actorName].remove_child_object_binding(bindings[0]) # binding is going to change - delete and create new
                    folders = animFolder.get_child_folders()
                    for f in folders:
                        if f.get_folder_name() == actorName:
                            childFolder = f
                            break
                    # Delete all the tracks
                    # tracks = bindings[0].get_tracks()
                    # for track in tracks:
                    #     if str(track.get_display_name()) == 'Animation':
                    #         anim_track = track
                    #         sections = anim_track.get_sections()
                    #         for section in sections: # Remove the sections so we can add a new one
                    #             anim_track.remove_section(section)
                    bindings[0].remove() # No need to delete the individual tracks, just delete the old binding
                else:
                    childFolder = sequence.add_root_folder_to_sequence(actorName)
                    animFolder.add_child_folder(childFolder)
                childFolderNamesDict[actorName] = childFolder
                actorBinding = sequence.add_possessable(childActor)
                childFolder.add_child_object_binding(actorBinding)

                # Finding existing tracks and section
                #if (len(tracks) == 0): # Only create the track if it's not already there
                #    actorBinding = sequence.add_possessable(manifest[actor]['actor'])
                #    animFolder.add_child_object_binding(actorBinding)

                if anim_track == None:
                    anim_track = actorBinding.add_track(unreal.MovieSceneSkeletalAnimationTrack)

                anim_section = anim_track.add_section()
                anim_section.set_range(animStart, animStop)
                # Import/Re-Import the fbx
                destPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/anm/'
                destName = actorName + '_anm'
                # Build the right skeletal path based on the BP properties !!
                skeletonPath = manifest[actor]['skeletalMesh']
                doAnimFBXImport(fbxPath, destPath, destName, skeletonPath, replaceExisting=True)

                # Create anim tracks assignments
                # Get the animation sequence asset
                anim_seq = unreal.load_asset(destPath + destName)

                # Get the section, get the parameters, set animation to anim sequence asset
                anim_section.params.animation = anim_seq
                anim_section.params.play_rate = 0.999999

    # Look for the visibility track and sections, then set all other shots to hidden
    allMasterTracks = sequence.get_master_tracks()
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

    # Add the visibility track, if not already there.
    if visTrack == None:
        visTrack = sequence.add_master_track(track_type=unreal.MovieSceneLevelVisibilityTrack)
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
    visLevels = findAllVisLevels(seq, shot, manifest)
    level_vis_visible_section.set_level_names(visLevels)

    hiddenLevels = findAllHiddenLevels(seq, shot, manifest)
    level_vis_hidden_section.set_level_names(hiddenLevels)

    # Refresh to visually see the new tracks and sections added
    unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()

    # save the master sequencer
    unreal.EditorAssetLibrary().save_asset(sequenceAsset, only_if_is_dirty=False)


    # Create folder for anim version

    return

def findAllHiddenLevels(seq, shot, manifest):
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
            # Don't check for existence, as these levels can be added later
            hiddenLevels.append(sh + '_anm')
            hiddenLevels.append(sh + '_fx')
            hiddenLevels.append(sh + '_crd')
            hiddenLevels.append(sh + '_lmb')

    # Handle env levels!!
    envLevels = []
    # Look for any manifest that's not in this shot and add them to the hidden levels
    for actor in list(manifest.keys()):
        assetType = manifest[actor]['assetType']
        if assetType == 'env':
            envLevels.append(actor)

    # Build path to env folder
    shotTokens = shot.split('_')
    zeroShot =  shotTokens[0] + '_0000'
    envFolderPath = productionArea + '/' + showVars['showName'] + '/prd/' + showVars['shotArea'] + '/' + seq + '/unreal/Content/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + zeroShot + '/env'

    if os.path.exists(envFolderPath) == 1:
        envContents = os.listdir(envFolderPath)
        for env in envContents:
            if env.endswith('.umap'):
                envName = env.split('.')[0]
                if envName not in envLevels:
                    hiddenLevels.append(envName)

    return hiddenLevels

def findAllVisLevels(seq, shot, manifest):
    global shotList

    visLevels = []

    #visLevels.append('Layout')
    visLevels.append('Light')

    visLevels.append(shot + '_anm') # this definitely exists

    lvlPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/fx/' + shot + '_fx'
    if unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        visLevels.append(shot + '_fx')
    lvlPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/crd/' + shot + '_crd'
    if unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        visLevels.append(shot + '_crd')
    lvlPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/lmb/' + shot + '_lmb'
    if unreal.EditorAssetLibrary.does_asset_exist(lvlPath):
        visLevels.append(shot + '_lmb')

    # Handle env levels!!
    for actor in list(manifest.keys()):
        assetType = manifest[actor]['assetType']
        if assetType == 'env':
            visLevels.append(actor)

    return visLevels

def doTranformFBXImport(bindings, sequence, input_fbx_file):
    world = unreal.EditorLevelLibrary.get_editor_world()  # gets the current world object
    # Set Options for fbx import
    import_options = unreal.MovieSceneUserImportFBXSettings()
    import_options.set_editor_property("create_cameras", False)
    import_options.set_editor_property("reduce_keys", False)
    import_options.set_editor_property("match_by_name_only", False)
    import_options.set_editor_property("replace_transform_track", True)
    import_options.set_editor_property("force_front_x_axis", False)

    unreal.SequencerTools.import_level_sequence_fbx(world, sequence, bindings, import_options, input_fbx_file)
    return
def doAnimFBXImport(sourcePath, destPath, destName, skeletonPath, replaceExisting=True) :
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

    # Snap to closest boundary
    options.anim_sequence_import_data.set_editor_property('snap_to_closest_frame_boundary', True)

    AssetImportTask.set_editor_property('options', options)

    AssetTools.import_asset_tasks([AssetImportTask])
    return

def doImport():
    global seqComboBox
    global versComboBox
    global midWindow
    global bottomWindow

    seq = seqComboBox.currentText()
    bottomWindow.clear()
    errTxt = bottomWindow.text()

    # Okay, for each shot that's checked, let's import/update the animation
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)
        if checkBox.isChecked():
            shotName = midWindow.item(row,0).text()
            #vers = getPublishedAnimVersion(seq, shotName)
            dropDown = midWindow.cellWidget(row, 1)
            vers = dropDown.currentText()
            manifestPath = productionArea + '/'  + showVars['showName'] + '/pub/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/' + vers + '/anm.json'
            if os.path.exists(manifestPath):
                with open(manifestPath, 'r') as f:
                    jsonString = f.read()
                manifest = json.loads(jsonString)

                # If the manifest has environments, also import each environment !!!
                f_unrealUtils.createAndSetLevel(seq, shotName, 'anm')

                manifest = buildEnvInstances(manifest, shotName)  # build environment level and instance, if not already there - First

                f_unrealUtils.createAndSetLevel(seq, shotName, 'anm') # Calling this twice, instead of the set function... works? don't know

                manifest = buildAnimInstances(manifest, shotName) # build all the instances, if not already there


                # import/reimport the animation fbx
                # load the right sequencer and import/update the tracks with the fbx
                loadSequencer(seq, shotName, manifest, vers)

                # Drop down an anm version folder in the anim diretory - lol forgot to do this
                verDir = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/' + vers
                asset_util = unreal.EditorAssetLibrary()
                currentVersion = findCurVersion(seq, shotName)
                # Need to find old version dir
                if currentVersion != None and currentVersion != vers:
                    curDir = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/' + currentVersion
                    if asset_util.does_directory_exist(curDir):
                        asset_util.delete_directory(curDir)

                # create the new version directory
                if not asset_util.does_directory_exist(verDir):
                    asset_util.make_directory(verDir)
            else:
                errTxt += 'Shot Manifest for shot: ' + shotName + ' does not exist!\n'

            # Need to save all levels in between new level creation
            #currWorld = unreal.EditorLevelLibrary.get_editor_world()
            #lvlPath = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/' + shotName + '_anm'
            unreal.EditorLoadingAndSavingUtils.save_current_level()
            #zeroShot = 'p' + seq + '_0000'
            #assLvl = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + zeroShot + '/' + zeroShot + '_ASS'
            unreal.LevelEditorSubsystem().set_current_level_by_name(seq + '_ASS')
            unreal.EditorLoadingAndSavingUtils.save_current_level()

    if errTxt != '':
        bottomWindow.setText(errTxt)

    fillMidWindow()

    return

def findCurVersion (seq, shotName):
    verDir = '/Game/'  + showVars['showName'] + '/'  + showVars['shotArea'] + '/' + seq + '/' + shotName + '/anm/'

    uAssets = unreal.EditorAssetLibrary.list_assets(verDir, recursive=False, include_folder=True)
    uAssets.sort()
    idx = 0
    currentVersion = None
    for idx in range(len(uAssets)):
        if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]):  # if this is a directory
            currentVersion = uAssets[idx].split('/')[-2]

    return currentVersion

def fillMidWindow():
    global midWindow
    global shotList
    global seqComboBox
    global bottomWindow

    midWindow.clear()
    seq = seqComboBox.currentText()

    midWindow.setColumnCount(4)
    midWindow.setHorizontalHeaderLabels(['Shot', 'Pub Ver', 'Curr Ver', 'Update'])

    shotKeys = list(shotList.keys())

    # Get our sequence from the working dir
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    workingSeq = tokens[4]
    errTxt = bottomWindow.text()

    if seq != workingSeq:
        errTxt += 'Warning, selected sequence does not match working sequence!\n'

    if seq in shotKeys:
        shots = list(shotList[seq].keys())
        midWindow.setRowCount(len(shots))
        shots.sort()
        rowCount = 0
        for shot in shots:
            # Get the max published version
            pubVersions = getPublishedAnimVersion(seq, shot)
            # Get the current version
            curVersion = getCurrentAnimVersion(seq, shot)

            dropDown = QtWidgets.QComboBox(parent=midWindow)
            dropDown.addItems(pubVersions)

            midWindow.setItem(rowCount, 0, QtWidgets.QTableWidgetItem(shot))
            midWindow.setCellWidget(rowCount, 1, dropDown)
            midWindow.setItem(rowCount, 2, QtWidgets.QTableWidgetItem(curVersion))
            checkBox = QtWidgets.QCheckBox(parent=midWindow)
            checkBox.setStyleSheet("text-align: center; margin-left:50%; margin-right:50%;")
            midWindow.setCellWidget(rowCount, 3, checkBox)

            rowCount += 1
    header = midWindow.horizontalHeader()
    header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
    midWindow.resizeColumnToContents(3)

    #bottomWindow.clear()
    if errTxt != '':
        bottomWindow.setText(errTxt)
    return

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

def getPublishedAnimVersion(seq, shot):
    maxVersion = ['None']
    pubPath = productionArea + '/'  + showVars['showName'] + '/pub/'  + showVars['shotArea'] + '/' + seq + '/' + shot + '/anm/'
    if os.path.exists(pubPath):
        versions = os.listdir(pubPath)
        if 'bakes' in versions:
            versions.remove('bakes')
        if os.path.exists(pubPath + '/000.lnk'):
            versions.remove('000.lnk')  # remove version 000
        versions.sort(reverse=True)
        if len(versions) > 0:
            maxVersion = versions

    return maxVersion

def selectAll():
    global midWindow
    global allSelected

    numRows = midWindow.rowCount()
    allSelected = not allSelected

    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 3)
        checkBox.setChecked(allSelected)
    return

def setupGUI():
    global seqList
    global shotList
    global seqComboBox
    global mainWindow
    global midWindow
    global autoUpdate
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
    mainWindow.setWindowTitle('Fathom Unreal Shot Importer')
    mainWindow.setMinimumSize(640, 480)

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

    importButton = QtWidgets.QPushButton('Import/Update', parent=topWindow)
    importButton.clicked.connect(doImport)
    topLayout.addWidget(seqComboBox)
    topLayout.addWidget(selectAllButton)
    topLayout.addWidget(importButton)
    topWindow.setLayout(topLayout)

    # Mid - a list of the shots with the ability to multiselect

    autoUpdate = QtWidgets.QCheckBox(parent=midWindow)
    autoUpdate.setText('Auto Update Assets')
    autoUpdate.setStyleSheet("text-align: center; margin-left:50%; margin-right:50%;")
    autoUpdate.setChecked(True)
    # Bottom
    bottomWindow = QtWidgets.QLabel(parent=mainWindow)

    fillMidWindow()
    mainLayout.addWidget(topWindow)
    mainLayout.addWidget(midWindow)
    mainLayout.addWidget(autoUpdate)
    mainLayout.addWidget(bottomWindow)
    mainWindow.setLayout(mainLayout)
    mainWindow.show()

    return

def runMe():
    loadJsons()

    # Build the GUI to select the version of the layout to import

    setupGUI()

    return

