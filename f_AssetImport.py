import unreal
import sys
#import shotgun_api3 as sg
from PySide6.QtWidgets import *
from PySide6 import QtCore


import json
import os
import f_ModelImport
import f_RigImport
import f_TextureImport
import f_GroomImport
import f_ChrRig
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


typeToDisk = {'Character': 'chr', 'Prop': 'prp', 'Set': 'set', 'Environment': 'env', 'Vehicle': 'vhl',
              'Weapon': 'wep', 'HDR': 'hdr', 'Shader': 'shd', 'Vegetation': 'veg'}
diskToType = {'chr': 'Character', 'prp': 'Prop', 'set': 'Set', 'env': 'Environment', 'vhl': 'Vehicle',
              'wep': 'Weapon', 'hdr': 'HDR', 'shd': 'Shader', 'veg': 'Vegetation'}

assetDepartments = ['mdl', 'tex', 'rig', 'grm']

currentVersion = None

def loadJsons():
    global users
    global typesAndCats
    global assetsByID
    global assetVersions
    global typesList

    usersJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['dataArea'] + '/users.json'
    with open(usersJsonPath, 'r') as f:
        jsonString = f.read()
    users = json.loads(jsonString)

    typesAndCatsPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['dataArea'] + '/assetTypesAndCategories.json'
    with open(typesAndCatsPath, 'r') as f:
        jsonString = f.read()
    typesAndCats = json.loads(jsonString)

    assetsByIDPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['dataArea'] + '/assetsByID.json'
    with open(assetsByIDPath, 'r') as f:
        jsonString = f.read()
    assetsByID = json.loads(jsonString)

    # Load the show versions from SG cache:
    versionsJsonPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['dataArea'] + '/assetVersions.json'
    with open(versionsJsonPath, 'r') as f:
        jsonString = f.read()
    assetVersions = json.loads(jsonString)

    typesList = list(typesAndCats.keys())

    return
def fillMidWindow () :
    global typesAndCats
    global typesList
    global catsList
    global midWindow
    global midWindowLayout
    global itemLayouts
    global assetDepartments
    global diskToType
    global projPath
    global assetsByID

    perItemWidget = QWidget()
    perItemLayout = QHBoxLayout()
    itemLabel = QLabel("Pick an asset: ", parent=midWindow)
    AssetTypeBox = QComboBox(parent=midWindow)
    AssetTypeBox.addItems(typesList)
    CatsTypeBox = QComboBox(parent=midWindow)
    AssetBox = QComboBox(parent=midWindow)
    DeptTypeBox = QComboBox(parent=midWindow)

    perItemLayout.addWidget(itemLabel)
    perItemLayout.addWidget(AssetTypeBox)
    perItemLayout.addWidget(CatsTypeBox)
    perItemLayout.addWidget(AssetBox)
    perItemLayout.addWidget(DeptTypeBox)
    perItemWidget.setLayout(perItemLayout)
    itemLayouts.append(perItemLayout)
    midWindowLayout.addWidget(perItemWidget)

    # First figure out if what asset type, category, and name we have based on project path
    chunks = projPath.split('/')
    if len(chunks) > 8 and chunks[7] == 'unreal':  # If we are in the standard unreal asset project path
        type = chunks[4]
        category = chunks[5]
        assetName = chunks[6]

        catsList = typesAndCats[diskToType[type]]
        CatsTypeBox.addItems(catsList)

        AssetTypeBox.setCurrentIndex(typesList.index(diskToType[type]))
        CatsTypeBox.setCurrentIndex(catsList.index(category))
        # get all assets with this type and cat
        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == diskToType[type] and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
        AssetBox.addItems(assetNames)
        AssetBox.setCurrentIndex(assetNames.index(assetName))

        publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName

        publishedDepartments = os.listdir(publishPath)

        for dept in publishedDepartments:
            if dept in assetDepartments:
                DeptTypeBox.addItem(dept)

    AssetTypeBox.currentIndexChanged.connect(TypeSelectionChanged)
    CatsTypeBox.currentIndexChanged.connect(CatsSelectionChanged)
    AssetBox.currentIndexChanged.connect(assetSelectionChanged)
    DeptTypeBox.currentIndexChanged.connect(deptSelectionChanged)
    deptSelectionChanged()

    midWindow.setLayout(midWindowLayout)

def TypeSelectionChanged():
    global itemLayouts
    global assetsByType
    global catsList
    global typesList
    global assetsByID

    type = itemLayouts[0].itemAt(1).widget().currentText()
    catsList = typesAndCats[type]
    itemLayouts[0].itemAt(2).widget().clear()
    itemLayouts[0].itemAt(2).widget().addItems(catsList)
    category = itemLayouts[0].itemAt(2).widget().currentText()
    itemLayouts[0].itemAt(3).widget().clear()
    itemLayouts[0].itemAt(4).widget().clear()
    try:
        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
        itemLayouts[0].itemAt(3).widget().addItems(assetNames)
    except:
        print("No such category in selected type")

    return ()

def CatsSelectionChanged():
    # We don't care what's changed. Just go through the whole list and get all types and categories and
    # then update the asset selection dropdown
    global itemLayouts
    global assetsByType
    global catsList
    global typesList
    global assetsByID
    global curVersLabel

    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    itemLayouts[0].itemAt(3).widget().clear()
    itemLayouts[0].itemAt(4).widget().clear()
    curVersLabel.setText("No matching versions in Unreal")
    try:
        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
        itemLayouts[0].itemAt(3).widget().addItems(assetNames)
    except:
        print ("No such category in selected type")

    return()

def selectionChanged():
    # We don't care what's changed. Just go through the whole list and get all types and categories and
    # then update the asset selection dropdown
    global itemLayouts
    global assetsByType
    global curVersLabel


    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    itemLayouts[0].itemAt(3).widget().clear()
    itemLayouts[0].itemAt(4).widget().clear()
    curVersLabel.setText("No matching versions in Unreal")
    try:
        assetNames = list(assetsByType[type][category].keys())
        itemLayouts[0].itemAt(3).widget().addItems(assetNames)

    except:
        print ("No such category in selected type")

    return()

def assetSelectionChanged():
    global itemLayouts
    global projPath
    global curVersLabel
    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    assetName = itemLayouts[0].itemAt(3).widget().currentText()
    itemLayouts[0].itemAt(4).widget().clear()
    curVersLabel.setText("No matching versions in Unreal")


    publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + typeToDisk[type] + '/' + category + '/' + assetName

    if os.path.exists(publishPath):
        publishedDepartments = os.listdir(publishPath)

        for dept in publishedDepartments:
            if dept in assetDepartments:
                itemLayouts[0].itemAt(4).widget().addItem(dept)

        deptSelectionChanged()

def deptSelectionChanged():
    global itemLayouts
    global typeToDisk
    global versionList
    global curVersLabel
    global currentVersion
    type = typeToDisk[itemLayouts[0].itemAt(1).widget().currentText()]
    category = itemLayouts[0].itemAt(2).widget().currentText()
    assetName = itemLayouts[0].itemAt(3).widget().currentText()
    dept = itemLayouts[0].itemAt(4).widget().currentText()

    asset_util = unreal.EditorAssetLibrary()

    # Get the published versions
    publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + \
                  assetName + '/' + dept

    versionList.clear()

    if os.path.exists(publishPath) :
        publishedVersions = os.listdir(publishPath)

        if os.path.exists(publishPath + '/000.lnk') :
            publishedVersions.remove('000.lnk') # remove version 000
        versionList.addItems(publishedVersions)

    # Get the current version from the unreal uassets
    unrealPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/'
    contents = asset_util.list_assets(unrealPath, False, True)
    print (contents)
    if len(contents) == 1:  # this is a correct version folder - other wise complain and exit
        unrealVers = contents[0].split('/')[-2]
    else:
        unrealVers = '001'

    uAssetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/' + dept + '/'
    uAssets = unreal.EditorAssetLibrary.list_assets(uAssetPath, recursive=False, include_folder=True)
    idx = 0
    currentVersion = None
    folderVersion = None
    curVersLabel.setText("No matching versions in Unreal")
    # First check in uassets path
    uAssets.sort()
    for idx in range(len(uAssets)):
        if unreal.EditorAssetLibrary.does_directory_exist(uAssets[idx]): # if this is a directory
            folderVersion =  uAssets[idx].split('/')[-2]

        else: # this is an asset, let's check for RelativeFileName
            tagValues = unreal.EditorAssetLibrary.get_tag_values(uAssets[idx])
            keys = list(tagValues.keys())
            if 'AssetImportData' in keys:
                importData = json.loads(tagValues['AssetImportData'])

                importFilePath = importData[0]['RelativeFilename']
                chunks = importFilePath.split('/')
                if len(chunks) > 9 and chunks[8].isnumeric():
                    currentVersion = chunks[8]
                    curVerText = "Current Version: " + assetName + ' in ' + dept + ' is version ' + currentVersion
                    curVersLabel.setText(curVerText)
    # If not found, check in folder dir
    if (currentVersion == None or not currentVersion.isnumeric()) and folderVersion != None:
        currentVersion = folderVersion
        curVerText = "Current Version: " + assetName + ' in ' + dept + ' is version ' + currentVersion
        curVersLabel.setText(curVerText)
    #editor_util = unreal.unreal.EditorUtilityLibrary()
    #unreal.EditorAssetLibrary.rename_directory('/Game/peach/assets/chr/adltM/WarboyA/grm2', '/Game/peach/assets/chr/adltM/WarboyA/grm')
    #asset_util = unreal.EditorAssetLibrary()

    return



def doConsolidateData():
    global typeToDisk
    global versionList
    global currentVersion
    global itemLayouts
    global confirmLabel

    # Get the selected asset type, category, name, dept, and publish version

    type = typeToDisk[itemLayouts[0].itemAt(1).widget().currentText()]
    category = itemLayouts[0].itemAt(2).widget().currentText()
    assetName = itemLayouts[0].itemAt(3).widget().currentText()
    dept = itemLayouts[0].itemAt(4).widget().currentText()
    versionSelected = versionList.currentItem().text()
    isBatch = 0

    doImport(type, category, assetName, dept, versionSelected, currentVersion, isBatch)

def doImport(type, category, assetName, dept, versionSelected, currentVersion, isBatch):
    global typeToDisk
    global versionList
    global itemLayouts
    global confirmLabel


    ### I am changing how this information is passed into 'doImport' as I intend to devise an 'Unreal Batch Bundle' tool and would be passing as Arguments ###

    #type = typeToDisk[itemLayouts[0].itemAt(1).widget().currentText()]
    #category = itemLayouts[0].itemAt(2).widget().currentText()
    #assetName = itemLayouts[0].itemAt(3).widget().currentText()
    #dept = itemLayouts[0].itemAt(4).widget().currentText()
    #versionSelected = versionList.currentItem().text()
    confirmText = ''
    asset_util = unreal.EditorAssetLibrary()

    if versionSelected != None and versionSelected != currentVersion:
        sourcePath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + \
                  assetName + '/' + dept + '/' + str(versionSelected)

        # Need to get the current unreal version:
        unrealPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/'
        contents = asset_util.list_assets(unrealPath, False, True)
        if len(contents) == 0: # nothing in here - let's make the vers 001 dir
            versOne = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/001/'
            contents.append(versOne) # So we go into the next if block
            asset_util.make_directory(versOne)

        if len(contents) == 1: # this is a correct version folder - other wise complain and exit
            unrealVers = contents[0].split('/')[-2]

            # Get the target unreal uasset path
            print(versionSelected)
            uAssetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/' + dept + '/' + versionSelected + '/'
            if currentVersion != None:
                currentVersionPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/' + dept + '/' + currentVersion
            # Depending on the department asset type, do the import

            if currentVersion == None:
                replaceExisting = False
            else :
                replaceExisting = True
                # Need to delete the current version.
                currentVersionPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/' + dept + '/' + currentVersion

                if dept != "tex": # We have different plans for textures!!!
                    asset_util.delete_directory(currentVersionPath)


            if not asset_util.does_directory_exist(uAssetPath) :
                # Create the directories
                if dept != "tex": # Different plans for Tex import!
                    asset_util.make_directory(uAssetPath)

            if (asset_util.does_directory_exist(uAssetPath)) :
                # Do the import
                if dept == 'mdl':
                    # Find the source fbx
                    filePath = sourcePath + '/' + assetName + '.fbx'
                    f_ModelImport.doImport(filePath, uAssetPath, assetName, True, replaceExisting)
                    confirmText = 'Model Imported'
                elif dept == 'rig':
                    # Find the source fbx
                    filePath = sourcePath + '/' + assetName + '.fbx'
                    f_RigImport.doImport(filePath, uAssetPath, assetName, replaceExisting)

                    if type == 'chr':
                        # Now that we are imported. Let's add a compatible skeleton and set the joint retargeting options correctly

                        #masterSkeleton = unreal.load_object(
                        #    name='/Game/' + showVars['showName'] + '/fathomAssetContent/assets/chr/generic/maleStandard/rig/maleStandard_master_Skeleton',
                        #    outer=None)
                        importSkeleton = unreal.load_object(name=uAssetPath + assetName + '_Skeleton', outer=None)
                        #importSkeleton.add_compatible_skeleton(masterSkeleton)

                        # Joint retargeting mode - doesn't work - doc says read/write, but seems to be read only
                        '''
                        defaultBones = ['Group', 'DeformationSystem', 'Root_M']
                        refPose = importSkeleton.get_reference_pose()
                        boneNames = refPose.get_bone_names()
                        bones = importSkeleton.get_editor_property('bone_tree')
                        for i in range(len(boneNames)):
                            if boneNames[i] not in defaultBones:
                                bones[i].set_editor_property('translation_retargeting_mode', unreal.BoneTranslationRetargetingMode.SKELETON)
                                print(bones[i].get_editor_property('translation_retargeting_mode')) # doesn't seem to stick
                        '''

                        oldRigPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/' + assetName + '_CtrlRig'
                        if unreal.EditorAssetLibrary.does_asset_exist(oldRigPath):
                            unreal.EditorAssetLibrary.delete_asset(oldRigPath)

                        oldVersion = currentVersion
                        deptSelectionChanged()

                        # Run the character autorig if importing from published area
                        publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName
                        # Load the show types and categories from SG cache:
                        bonesPath = publishPath + '/rig/' + currentVersion + '/' + assetName + '.json'
                        currentVersion = oldVersion

                        skelMeshPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/' + assetName + '.' + assetName
                        #if os.path.exists(bonesPath): # only run if the bonesPath exists
                        #    f_ChrRig.createCtrlRig(skelMeshPath)

                        rigPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/' + assetName + '_CtrlRig'
                        physicsPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/' + assetName + '_PhysicsAsset'
                        skelPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/' + assetName + '_Skeleton'

                        unreal.EditorAssetLibrary.save_asset(skelMeshPath, only_if_is_dirty=False)
                        unreal.EditorAssetLibrary.save_asset(rigPath, only_if_is_dirty=False)
                        unreal.EditorAssetLibrary.save_asset(physicsPath, only_if_is_dirty=False)
                        unreal.EditorAssetLibrary.save_asset(skelPath, only_if_is_dirty=False)

                        confirmText = 'Rig Imported: REMEMBER TO CHANGE THE SKELETON RETARGETING MODE: <Double click on Skeleton> -> <Gear Menu> -> "Show Retargeting Options"'

                    else :
                        confirmText = 'Rig Imported'

                elif dept == 'grm':
                    f_GroomImport.doImport(sourcePath, uAssetPath, replaceExisting)
                    confirmText = 'Groom Imported'

                #TODO:// Create a blueprint actor node and embed both the rig or mdl its respective directory. Put it into the bp directory of the asset
                if dept == 'mdl':
                    packagePath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/mdl/' + versionSelected + '/ass'
                    if not asset_util.does_directory_exist(packagePath):
                        asset_util.make_directory(packagePath)
                    assetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/mdl/' + versionSelected
                    if not asset_util.does_asset_exist(packagePath + '/' + assetName): # only run if the bp asset is not already there
                        make_blueprint_asset(assetName, assetPath, packagePath, False, False, None)
                if dept == 'rig':
                    #skelMeshPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/rig/' + versionSelected + '/' + assetName + '.' + assetName
                    packagePath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected + '/ass'
                    if not asset_util.does_directory_exist(packagePath):
                        asset_util.make_directory(packagePath)
                    assetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected
                    #if not asset_util.does_asset_exist( packagePath + '/' + assetName):  # only run if the bp asset is not already there
                    make_blueprint_asset(assetName, assetPath, packagePath, True,False, None)
                if dept == 'grm':
                    # Get the right rig version
                    rigPath = '/Game/' + showVars[
                        'showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers
                    packagePath = f_unrealUtils.findRigPath(rigPath, assetName)
                    assetPath = '/Game/' + showVars[
                        'showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/grm/' + versionSelected
                    print ('DEBUG' + packagePath)
                    if not asset_util.does_asset_exist(packagePath):
                        confirmText = 'Rig must be created before the groom. Groom not imported successfully'
                    # assetPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/' + unrealVers + '/rig/' + versionSelected
                    # if not asset_util.does_asset_exist( packagePath + '/' + assetName):  # only run if the bp asset is not already there
                    make_blueprint_asset(assetName, assetPath, packagePath, False, True, sourcePath)

                '''
                # delete the old version directory
                if currentVersion != None:
                    verDir = uAssetPath + '/' + currentVersion
                    if asset_util.does_directory_exist(verDir) :
                        asset_util.delete_directory(verDir)
    
                deptSelectionChanged() # update current version
                # create the new version directory
                verDir = uAssetPath + '/' + currentVersion
                if not asset_util.does_directory_exist(verDir) :
                    asset_util.make_directory(verDir)
                '''

                # Refresh GUI:
                if isBatch == 0:
                    deptSelectionChanged()
                    # pop up confirmation and warning dialogue
                    confirmLabel.setText(confirmText)
                    confirmWindow.show()
            else:
                if dept == 'tex':
                    if currentVersion == None:
                        currentVersionPath = uAssetPath
                    f_TextureImport.doImport(sourcePath, uAssetPath, replaceExisting, currentVersionPath)
                    confirmText = 'Textures Imported'

        else:
            print ('Cannot find unreal asset bundle version directory - check with Yan')
            if isBatch == 0:
                confirmText += 'Cannot find unreal asset bundle version'
                confirmLabel.setText(confirmText)
                confirmWindow.show()
    return

uAssetImportWindow = None
versionList = []
midWindow = None
midWindowLayout = None
itemLayouts = []
projPath = None
curVersLabel = None

def make_blueprint_asset(assetName, assetPath, packagePath, is_rig, is_groom, groomAssetPath):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", unreal.Actor)

    # make the blueprint
    if not is_groom:
        asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
        blueprint = asset_tools.create_asset(assetName, packagePath, None, factory)
    else:
        blueprint = unreal.load_asset(packagePath)
        packagePath = '/'.join(packagePath.split('/')[0:-1])
        print(packagePath)
    # get the root data handle
    subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle = subsystem.k2_gather_subobject_data_for_blueprint(blueprint)[0]

    # add the static mesh components

    # add sub object
    if not is_rig and not is_groom:
        sub_handle, fail_reason = subsystem.add_new_subobject(
            unreal.AddNewSubobjectParams(
                parent_handle=root_data_handle,
                new_class=unreal.StaticMeshComponent,
                blueprint_context=blueprint))
        if not fail_reason.is_empty():
            raise Exception("ERROR from sub_object_subsystem.add_new_subobject: {fail_reason}")

        subsystem.attach_subobject(root_data_handle, sub_handle)
    elif is_rig:
        sub_handle, fail_reason = subsystem.add_new_subobject(
            unreal.AddNewSubobjectParams(
                parent_handle=root_data_handle,
                new_class=unreal.SkeletalMeshComponent,
                blueprint_context=blueprint))
        if not fail_reason.is_empty():
            raise Exception("ERROR from sub_object_subsystem.add_new_subobject: {fail_reason}")

        subsystem.attach_subobject(root_data_handle, sub_handle)
    elif is_groom:
        groomComponents = {}
        for fname in os.listdir(groomAssetPath):
            if fname.endswith('.abc'):
                groomName = fname.split('.')[0]
                root_data_handle: unreal.SubobjectDataHandle = subsystem.k2_gather_subobject_data_for_blueprint(
                    blueprint)
                objects = []
                for handle in root_data_handle:
                    subobject = subsystem.k2_find_subobject_data_from_handle(handle)
                    objects.append(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobject))
                found = False
                for object in objects:
                    # We are just returning the first static mesh
                    if "GroomComponent" in str(object) and object.get_name() == groomName + '_GEN_VARIABLE' :
                        found = True
                        groomComponents[groomName] = object
                if not found:
                    sub_handle, fail_reason = subsystem.add_new_subobject(
                        unreal.AddNewSubobjectParams(
                            parent_handle=root_data_handle[0],
                            new_class=unreal.GroomComponent,
                            blueprint_context=blueprint))
                    subsystem.rename_subobject(sub_handle, groomName)

                    if not fail_reason.is_empty():
                        raise Exception("ERROR from sub_object_subsystem.add_new_subobject: {fail_reason}")

                    subsystem.attach_subobject(root_data_handle[0], sub_handle)
                    groomComponents[groomName] = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subsystem.k2_find_subobject_data_from_handle(sub_handle))

    if not is_rig and not is_groom:
        mdlAsset = unreal.load_asset(assetPath + '/' + assetName)
        setStaticMeshInBP(blueprint, mdlAsset)

    # Set the static mesh/skeltal component to the assetPath
    elif is_rig:
        skelAsset = unreal.load_asset(assetPath + '/' + assetName)
        setSkeletalMeshInBP(blueprint, skelAsset)
    elif is_groom:
        # Load all possible groom assets and create binding assets for each groom.
        # bind the skeletal mesh to the broom
        assetTools = unreal.AssetToolsHelpers.get_asset_tools()
        skeletalPath = '/'.join(packagePath.split('/')[0:-1])  # all but the last ass path part
        skeletalPath += '/' + assetName
        print(skeletalPath)
        skelAsset = unreal.load_asset(skeletalPath)
        for fname in os.listdir(groomAssetPath):
            if fname.endswith('.abc'):
                groomName = fname.split('.')[0]
                groomPath = assetPath + '/' + groomName  # Need the content path
                groomAsset = unreal.load_asset(groomPath)

                groomBindingName = groomName + '_bnd'
                groomBindingPath = assetPath + '/' + groomBindingName

                groomBinding = assetTools.create_asset(
                    groomBindingName,
                    assetPath,
                    unreal.GroomBindingAsset,
                    unreal.GroomBindingFactory()
                )
                groomBinding.target_skeletal_mesh = skelAsset
                groomBinding.groom = groomAsset

                unreal.EditorAssetLibrary.save_asset(groomBindingPath, only_if_is_dirty=False)

                # attach the groom binding asset and groom asset to groom component
                groomComponents[groomName].set_groom_asset(groomAsset)
                #print("Debug Before")
                groomComponents[groomName].set_editor_property('binding_asset', groomBinding) # This seems to work
                groomComponents[groomName].set_binding_asset(groomBinding) # This either doesn't work or needs to be called twice.
                #print("Debug After")
                #groomComponents[groomName].set_enable_simulation(True) # Not turning on simulations just yet.. too much to add

                # TODO:// Figure out what needs to be added to turn on simluations.. a bit much for now

    # Save the asset
    unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
    unreal.EditorAssetLibrary.save_asset(packagePath + '/' + assetName, only_if_is_dirty=False)
    return

def setSkeletalMeshInBP(bp_asset, rigAsset):
    subsystem: unreal.SubobjectDataSubsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle: unreal.SubobjectDataHandle = subsystem.k2_gather_subobject_data_for_blueprint(bp_asset)
    objects = []

    # get components in blueprint
    for handle in root_data_handle:
        subobject = subsystem.k2_find_subobject_data_from_handle(handle)
        objects.append(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobject))

    # remove duplicates
    objects = list(dict.fromkeys(objects))
    # check if StaticMeshComponent and check the static_mesh parameter
    for object in objects:
        # We are just returning the first static mesh
        if "SkeletalMeshComponent" in str(object):
            print ('!!!DDEEEEBUGGGGGGG!!!!')
            object.set_skeletal_mesh_asset(rigAsset)
    return

def setStaticMeshInBP(bp_asset, mdlAsset):
    subsystem: unreal.SubobjectDataSubsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root_data_handle: unreal.SubobjectDataHandle = subsystem.k2_gather_subobject_data_for_blueprint(bp_asset)
    objects = []

    # get components in blueprint
    for handle in root_data_handle:
        subobject = subsystem.k2_find_subobject_data_from_handle(handle)
        objects.append(unreal.SubobjectDataBlueprintFunctionLibrary.get_object(subobject))

    # remove duplicates
    objects = list(dict.fromkeys(objects))

        # check if StaticMeshComponent and check the static_mesh parameter
    for object in objects:
        # We are just returning the first static mesh
        if "StaticMeshComponent" in str(object):
            object.set_static_mesh(mdlAsset)

    return

def doConfirm() :
    global confirmWindow
    confirmWindow.hide()

def doRig():
    global typeToDisk
    global versionList
    global currentVersion
    global itemLayouts
    global confirmLabel
    # Get the selected asset type, category, name, dept, and publish version
    print ("in here")
    type = typeToDisk[itemLayouts[0].itemAt(1).widget().currentText()]
    category = itemLayouts[0].itemAt(2).widget().currentText()
    assetName = itemLayouts[0].itemAt(3).widget().currentText()
    dept = itemLayouts[0].itemAt(4).widget().currentText()
    versionSelected = versionList.currentItem().text()
    confirmText = ''

    # Run the character autorig if importing from published area
    publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName

    bonesPath = publishPath + '/rig/' + currentVersion + '/' + assetName + '.json'

    skelMeshPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/rig/' + assetName

    ctrlRigPath = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + assetName + '/rig/' + assetName + '_CtrlRig'

    print (ctrlRigPath)

    if os.path.exists(bonesPath) and unreal.EditorAssetLibrary.does_asset_exist(ctrlRigPath):  # only run if the bonesPath exists
        f_ChrRig.autoRig(skelMeshPath, bonesPath)

def runMe() :

    global uAssetImportWindow
    global versionList
    global midWindow
    global midWindowLayout
    global itemLayouts
    global projPath
    global curVersLabel

    loadJsons()

    # Have to put these 3 lines in front of any PySide2 GUI code so it hooks into the Unreal event loop
    # otherwise UE5 will crash
    app = None
    if not QApplication.instance():
        app = QApplication(sys.argv)
        style_string = pyqtcss.get_style("dark_blue")
        app.setStyleSheet(style_string)

    uAssetImportWindow = QWidget()
    uAssetImportWindow.setWindowTitle('Fathom Unreal Asset Import')
    uAssetImportWindow.setMinimumSize(960, 480)
    uAssetImportWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
    uAssetImportLayout = QVBoxLayout()
    style_string = pyqtcss.get_style("dark_blue")
    uAssetImportWindow.setStyleSheet(style_string)
    uAssetImportWindow.show()

    midWindow = QWidget()
    midWindowLayout = QVBoxLayout()
    itemLayouts = [] # Storage list for all the item layouts because you can't get a Widget's Layout object in QT

    versWidget = QWidget()
    versionListWidget = QWidget()
    versionListLayout = QVBoxLayout()
    versionList = QListWidget(parent=uAssetImportWindow)
    versionListLabel = QLabel("Published Versions:", parent=uAssetImportWindow)
    versionListLayout.addWidget(versionListLabel)
    versionListLayout.addWidget(versionList)
    versionListWidget.setLayout(versionListLayout)

    curVersLabel = QLabel("Current Version:", parent=uAssetImportWindow)
    versLayout = QHBoxLayout()
    versLayout.addWidget(versionListWidget)
    versLayout.addWidget(curVersLabel)
    versWidget.setLayout(versLayout)

    projPath = unreal.Paths.project_dir()

    fillMidWindow()

    uAssetImportLayout.addWidget(midWindow)
    uAssetImportLayout.addWidget(versWidget)

    importButton = QPushButton('Import Assets', parent=uAssetImportWindow)
    importButton.clicked.connect(doConsolidateData)

    rigButton = QPushButton('Create CtrlRig', parent=uAssetImportWindow)
    rigButton.clicked.connect(doRig)

    uAssetImportLayout.addWidget(importButton)
    uAssetImportLayout.addWidget(rigButton)
    uAssetImportWindow.setLayout(uAssetImportLayout)
    uAssetImportWindow.show()
    unreal.parent_external_window_to_slate(uAssetImportWindow.winId())

    global confirmWindow
    global confirmLabel

    confirmWindow = QWidget()
    confirmLabel = QLabel(parent=confirmWindow)
    confirmButton = QPushButton('OK', parent=confirmWindow)
    confirmButton.clicked.connect(doConfirm)
    confirmLayout = QVBoxLayout()
    confirmLayout.addWidget(confirmLabel)
    confirmLayout.addWidget(confirmButton)
    confirmWindow.setLayout(confirmLayout)
    confirmWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)


    return