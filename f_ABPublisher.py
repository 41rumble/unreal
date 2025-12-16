import sys
from PySide6 import QtWidgets, QtGui, QtCore
import json
import os
import subprocess
from distutils.dir_util import copy_tree
import shutil
import unreal
#try:
#    import unreal.f_FixRedirect
#except ImportError:
#    print ('Cannot start! unreal.f_FixRedirect not found - need to run unreal updater')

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

diskToType = {'chr': 'Character', 'prp': 'Prop', 'set': 'Set', 'env': 'Environment', 'vhl': 'Vehicle',
              'wep': 'Weapon', 'hdr': 'HDR', 'shd': 'Shader', 'veg': 'Vegetation'}
typeToDisk = {'Character': 'chr', 'Prop': 'prp', 'Set': 'set', 'Environment': 'env', 'Vehicle': 'vhl',
              'Weapon': 'wep', 'Vegetation': 'veg', 'HDR': 'hdr', 'Shader': 'shd' }
selectedPath = ""
canPublish = False
artistName = None
userID = None

def loadJsons():
    global users
    global typesAndCats
    global assetsByID
    global assetVersions
    global typesList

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

# Create our asset window

def TypeSelectionChanged():
    global itemLayouts
    global assetsByType
    global catsList
    global typesList
    global assetsByID
    global typesAndCats

    type = itemLayouts[0].itemAt(1).widget().currentText()
    catsList = typesAndCats[type]
    itemLayouts[0].itemAt(2).widget().clear()
    itemLayouts[0].itemAt(2).widget().addItems(catsList)
    category = itemLayouts[0].itemAt(2).widget().currentText()
    itemLayouts[0].itemAt(3).widget().clear()
    try:
        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
        itemLayouts[0].itemAt(3).widget().addItems(assetNames)
    except:
        print("No such category in selected type")

    return ()

def CatsSelectionChanged ():
    # We don't care what's changed. Just go through the whole list and get all types and categories and
    # then update the asset selection dropdown
    global itemLayouts
    global assetsByType
    global catsList
    global typesList
    global assetsByID

    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    itemLayouts[0].itemAt(3).widget().clear()
    try:
        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])
        itemLayouts[0].itemAt(3).widget().addItems(assetNames)
    except:
        print ("No such category in selected type")

    return()

def assetSelectionChanged() :
    global itemLayouts
    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    asset = itemLayouts[0].itemAt(3).widget().currentText()

    itemLayouts[0].itemAt(4).widget().clear()
    # Look for artist's working dir on disk
    #workingDir = productionArea + '/' + showVars['showName'] + '/prd/assets/' + typeToDisk[type] + '/' + category + '/' + \
    #             asset + '/unreal/'
    #print(workingDir)
    #if os.path.exists(workingDir):
    #    dirContents = os.listdir(workingDir)
    #    itemLayouts[0].itemAt(4).widget().addItems(dirContents)
    itemLayouts[0].itemAt(4).widget().addItems(list(users.keys()))

def artistsSelectionChanged() :
    global unrealDirs
    global treeView
    global itemLayouts

    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    asset = itemLayouts[0].itemAt(3).widget().currentText()
    artist = itemLayouts[0].itemAt(4).widget().currentText()

    workingDir = productionArea + '/' + showVars['showName'] + '/prd/assets/' + typeToDisk[type] + '/' + category + '/' + \
                  asset + '/unreal/Content/' + showVars['showName'] + '/assets/' + typeToDisk[type] + '/' + category + '/' + asset

    print (workingDir)
    if os.path.exists(workingDir):
        treeView.setRootIndex(unrealDirs.setRootPath(workingDir))

def dirSelected(index):
    global selectedPath
    global unrealDirs
    selectedPath = unrealDirs.fileInfo(index).absoluteFilePath()
    print(selectedPath)

def fillMidWindow () :
    global typesList
    global catsList
    global midWindow
    global midWindowLayout
    global itemLayouts
    global topLevelSels

    perItemWidget = QtWidgets.QWidget()
    perItemLayout = QtWidgets.QHBoxLayout()
    itemLabel = QtWidgets.QLabel("Pick an Unreal Asset Bundle", parent=midWindow)
    AssetTypeBox = QtWidgets.QComboBox(parent=midWindow)
    AssetTypeBox.addItems(typesList)
    CatsTypeBox = QtWidgets.QComboBox(parent=midWindow)
    #CatsTypeBox.addItems(catsList)
    AssetBox = QtWidgets.QComboBox(parent=midWindow)
    ArtistTypeBox = QtWidgets.QComboBox(parent=midWindow)

    perItemLayout.addWidget(itemLabel)
    perItemLayout.addWidget(AssetTypeBox)
    perItemLayout.addWidget(CatsTypeBox)
    perItemLayout.addWidget(AssetBox)
    perItemLayout.addWidget(ArtistTypeBox)
    perItemWidget.setLayout(perItemLayout)
    itemLayouts.append(perItemLayout)
    midWindowLayout.addWidget(perItemWidget)

    AssetTypeBox.currentIndexChanged.connect(TypeSelectionChanged)
    CatsTypeBox.currentIndexChanged.connect(CatsSelectionChanged)
    AssetBox.currentIndexChanged.connect(assetSelectionChanged)
    ArtistTypeBox.currentIndexChanged.connect(artistsSelectionChanged)

    midWindow.setLayout(midWindowLayout)

    TypeSelectionChanged()
    projPath = unreal.Paths.project_dir()

    chunks = projPath.split('/')
    if len(chunks) > 8 and chunks[7] == 'unreal':  # If we are in the standard unreal asset project path
        type = chunks[4]
        category = chunks[5]
        assetName = chunks[6]

        catsList = typesAndCats[diskToType[type]]
        CatsTypeBox.addItems(catsList)

        assetNames = []
        for a in assetsByID.keys():
            if assetsByID[a]['type'] == diskToType[type] and assetsByID[a]['category'] == category:
                assetNames.append(assetsByID[a]['name'])

        AssetTypeBox.setCurrentIndex(typesList.index(diskToType[type]))
        CatsTypeBox.setCurrentIndex(catsList.index(category))
        AssetBox.setCurrentIndex(assetNames.index(assetName))

    return


def confirmPublish() :
    global unrealPubConfirmWindow
    global unrealInfoLabel
    global selectedPath
    global artistName
    global canPublish
    global userID
    global unrealDirs
    global itemLayouts
    global assetVersions

    canPublish = False

    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    assetName = itemLayouts[0].itemAt(3).widget().currentText()
    artistName = itemLayouts[0].itemAt(4).widget().currentText()

    for a in assetsByID.keys():
        if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category and assetsByID[a]['name'] == assetName:
            assetID = a

    workingDir = productionArea + '/' + showVars['showName'] + '/prd/assets/' + typeToDisk[type] + '/' + category + '/' + \
                 assetName + '/unreal/Content/' + showVars['showName'] + '/assets/' + typeToDisk[type] + '/' + category + \
                 '/' + assetName

    publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + typeToDisk[type] + '/' + category + '/' + assetName + '/unreal'
    # list the versions in this path - and get SG versions
    versions = os.listdir(publishPath)  # disk versions
    if (versions != []):
        versions.sort()
        # Handle new version creation
        maxDiskVer = int(versions[-1])

    else:
        maxDiskVer = 0

    versions = list(assetVersions[str(assetID)]['unreal'].keys())  # shotgun versions
    if (versions != []):
        versions.sort()
        # Handle new version creation
        maxSGVer = int(versions[-1])

    else:
        maxSGVer = 0

    # print(str(maxSGVer) + ' ' + str(maxDiskVer))
    newVer = str(max(maxSGVer, maxDiskVer) + 1).zfill(3)

    workingDir = workingDir + '/' + newVer
    print("Working Directory: " + workingDir)

    # must have either model or rig uassets
    if os.path.exists(workingDir + '/mdl'):
        for fname in os.listdir(workingDir + '/mdl'):
            if fname.isnumeric() and os.path.isdir(workingDir + '/mdl/' + fname):
                for f in os.listdir(workingDir + '/mdl/' + fname):
                    if f.endswith('.uasset') :
                        canPublish = True
                        break
    if os.path.exists(workingDir + '/rig'):
        for fname in os.listdir(workingDir + '/rig'):
            if fname.isnumeric() and os.path.isdir(workingDir + '/rig/' + fname):
                for f in os.listdir(workingDir + '/rig/' + fname):
                    if f.endswith('.uasset') :
                        canPublish = True
                        break

    if canPublish:
        publishText = "Publishing:\n"

        if assetName == "":  # no asset selected
            return ()
        publishText += '\t For: ' + artistName + '\tAsset: ' + assetName + ' ' + type + ' ' + category + '\n' + workingDir

        if (artistName != ""):
            try:
                userID = users[artistName]['id']
            except: # user name not in shotgun
                userID = "418"  # default to yours truly
        else:
            userID = "418"  # default to yours truly

    else :
        publishText = "No model or rig uassets found in asset directory - Can not publish - maybe a pub and prd version mismatch - see Yan"

    unrealInfoLabel.setText(publishText)
    unrealPubConfirmWindow.show()

def consolidateData():
    global itemLayouts
    global typeToDisk
    global assetTasks
    global assetVersions
    global assetsByType
    global users
    global artistName
    global unrealPubConfirmWindow
    global unrealEditLine
    global userID
    global canPublish
    global unrealInfoLabel

    type = itemLayouts[0].itemAt(1).widget().currentText()
    category = itemLayouts[0].itemAt(2).widget().currentText()
    asset = itemLayouts[0].itemAt(3).widget().currentText()
    description = unrealEditLine.text()

    isBatch = 0
    publishUnrealAB(type, category, asset, canPublish, artistName, description, isBatch)


def publishUnrealAB(type, category, asset, canPublish, artistName, description, isBatch):
    global itemLayouts
    global typeToDisk
    global assetTasks
    global assetVersions
    global assetsByType
    global users
    #global artistName
    global unrealPubConfirmWindow
    global unrealEditLine
    global userID
    #global canPublish
    global unrealInfoLabel

    loadJsons()

    #type = itemLayouts[0].itemAt(1).widget().currentText() *
    #category = itemLayouts[0].itemAt(2).widget().currentText() *
    #asset = itemLayouts[0].itemAt(3).widget().currentText() *
    for a in assetsByID.keys():
        if assetsByID[a]['type'] == type and assetsByID[a]['category'] == category and assetsByID[a]['name'] == asset:
            assetID = a
    #taskID = assetTasks[str(assetID)]['unreal']['id']
    type = typeToDisk[type]  # Convert to disk type for the rest of the script *

    if (asset != None) and canPublish:
        publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + asset + '/unreal'
        # list the versions in this path - and get SG versions
        versions = os.listdir(publishPath) # disk versions
        if (versions != []) :
            versions.sort()
            # Handle new version creation
            maxDiskVer = int(versions[-1])

        else :
            maxDiskVer = 0

        versions = list(assetVersions[str(assetID)]['unreal'].keys()) # shotgun versions
        if (versions != []) :
            versions.sort()
            # Handle new version creation
            maxSGVer = int(versions[-1])

        else :
            maxSGVer = 0

        #print(str(maxSGVer) + ' ' + str(maxDiskVer))
        newVer = str(max(maxSGVer, maxDiskVer) + 1).zfill(3)

        # Create the new dir
        outPath = publishPath + '/' + newVer
        zroOutPath = publishPath + "/000"

        #if not os.path.exists(outPath):
        #    os.mkdir(outPath)
        workingDir = productionArea + '/' + showVars['showName'] + '/prd/assets/' + type + '/' + category + '/' + \
                     asset + '/unreal/Content/' + showVars['showName'] + '/assets/' + type + '/' + category + \
                     '/' + asset + '/' + newVer

        if os.path.exists(workingDir):
            # Copy from source path to dest - creating dest directory
            shutil.copytree(workingDir, outPath, symlinks=False, ignore=None, ignore_dangling_symlinks=False, dirs_exist_ok=False)
        else:
            if isBatch == 0:
                unrealInfoLabel.setText('Version mismatch between pub and prd - see Yan about a manual fix')
            return

        # Changing this to a symlink via ssh:
        # gonna have to use a subprocess because maya doesn't have a ssh client.
        '''
        command = "P:\\peach\\admin\\pipelineTools\\symlink.exe "
        winVerPath = '\"' + productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + asset + '/unreal/' + newVer + '\" '
        zeroVerPath = '\"' + productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + asset + '/unreal/000\" '
        # if 000 is already there, the symlink tool will repoint it

        command += winVerPath
        command += zeroVerPath
        subprocess.call(command)
        #

        '''
        # # Going back to shortcuts for safety in windows
        # # shortcut 000 to the lastest version - using nircmdc.exe <target> <shortcut_path> <shortcut_name>
        # command = productionArea + "\\" +  showVars['showName'] + "\\" + showVars['adminArea'] + "\\" + showVars['toolsArea'] + "\\nircmdc.exe shortcut "
        # winVerPath = '\"' + productionArea + '\\' + showVars['showName'] + '\\pub\\assets' + '\\' + type + '\\' + category + '\\' + asset + '\\unreal\\' + newVer + '\" '
        # zeroVerPath ='\"' + productionArea + '\\' + showVars['showName'] + '\\pub\\assets' + '\\' + type + '\\' + category + '\\' + asset + '\\unreal\\' + '\" '
        # command += winVerPath
        # command += zeroVerPath
        # command += '\"000\"'
        #
        # subprocess.call(command) # this overwrites any old shortcut


        mdlZero = publishPath + "/000/mdl/"
        if os.path.exists(mdlZero):
            items = os.listdir(mdlZero)
            for i in items:
                shutil.rmtree(mdlZero + i)

        
        texZero = publishPath + "/000/tex/"
        if os.path.exists(texZero):
            items = os.listdir(texZero)
            for i in items:
                shutil.rmtree(texZero + i )


        # Copy to 000
        dstPath = publishPath + '/000'
        if os.path.exists(dstPath + '.lnk'):  # In case the path is there as a link, make it a dir instead
            os.remove(dstPath + '.lnk')
            os.mkdir(dstPath)
        if not os.path.exists(dstPath):
            os.mkdir(dstPath)

        copy_tree(outPath, dstPath)



        # Create the json version
        #description = unrealEditLine.text()

        assetVersionsPath = productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['dataArea'] + '/assetVersions.json'
        with open(assetVersionsPath, 'r') as f:
            jsonString = f.read()
        oldDict = json.loads(jsonString)

        newDict = {
            'artist': artistName,
            'description': description
        }

        oldDict[assetID]['unreal'][newVer] = newDict

        # Serializing json
        json_object = json.dumps(oldDict, indent=4)
        # Writing to sample.json
        with open(assetVersionsPath, "w") as outfile:
            outfile.write(json_object)

        # Serializing json - write to pub area - we don't want to do that because unreal thinks json files are it's own data
        # json_object = json.dumps(newDict, indent=4)
        # with open(outPath + '/notes.json', "w") as outfile:
        #    outfile.write(json_object)

        #command = "P:\\peach\\admin\\pipelineTools\\peachSGTools.exe -addVersion " \
        #          + newVer + ' ' + str(assetID) + ' ' + str(taskID) + ' ' + str(userID) + ' \"' + description + '\"'

        #print(command)
        #subprocess.call(command)  # send this to the cloud and don't look back

        #// Version up the asset version number -
        # have to create new dir and move subdirs over one by one and then delete the old version dir. !AK!

        #Try just a rename in code first
        asset_util = unreal.EditorAssetLibrary()
        srcDir = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + asset + '/' + newVer + '/'
        dstDir = '/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + asset + '/' + str(int(newVer) + 1).zfill(3) + '/'
        asset_util.rename_directory(srcDir, dstDir)

        # Then need to call clean up redirect on src and dst
        fix_up_redirectors(srcDir)
        fix_up_redirectors(dstDir)

        # Then can delete the src... yikes!
        asset_util.delete_directory(srcDir)

        # Save everything
        asset_util.save_directory('/Game/' + showVars['showName'] + '/assets/' + type + '/' + category + '/' + asset + '/' , False, True)
        # Done!
        print("Done")
        if isBatch == 0:
            unrealPubConfirmWindow.hide()

    return()
def fix_up_redirectors(inPath):
    redirectors = []
    lst = unreal.EditorAssetLibrary.list_assets(inPath, True, True)
    for path in lst:
        if unreal.EditorAssetLibrary.does_directory_exist(path):
            continue
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            asset_data = unreal.EditorAssetLibrary.find_asset_data(path)
            #asset_class = str(asset_data.asset_class) old code that doesn't work anymore
            asset_class = str(asset_data.get_full_name())
            if ('ObjectRedirector' in asset_class):
                redirectors.append(path)
                print(path)

    redirector_list = [redirector for redirector in redirectors]
    print(redirector_list)
    unreal.f_FixRedirect.fixup_referencers(redirector_list)
def runMe() :
    global midWindow
    global midWindowLayout
    global treeView
    global itemLayouts
    global unrealDirs
    global unrealPubWindow
    global unrealPubConfirmWindow
    global unrealEditLabel
    global unrealEditLine
    global unrealInfoLabel

    loadJsons()

    app = None
    if not QtWidgets.QApplication.instance():
        app = QtWidgets.QApplication(sys.argv)
        style_string = pyqtcss.get_style("dark_blue")
        app.setStyleSheet(style_string)

    unrealPubWindow = QtWidgets.QWidget()
    unrealPubWindow.setWindowTitle('Fathom Unreal Asset Bundle Publish')
    unrealPubWindow.setMinimumSize(1024, 540)
    unrealPubWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
    unrealPubLayout = QtWidgets.QVBoxLayout()

    style_string = pyqtcss.get_style("dark_blue")
    unrealPubWindow.setStyleSheet(style_string)
    topLevelItems = []

    midWindow = QtWidgets.QWidget()
    midWindowLayout = QtWidgets.QVBoxLayout()
    itemLayouts = [] # Storage list for all the item layouts because you can't get a Widget's Layout object in QT

    unrealPubLayout.addWidget(midWindow)

    # Directory listing window
    treeView = QtWidgets.QTreeView(parent=unrealPubWindow)
    unrealDirs = QtWidgets.QFileSystemModel(parent=unrealPubWindow)
    treeView.setModel(unrealDirs)
    treeView.setColumnWidth(0, 400)
    treeView.setColumnWidth(3, 250)
    unrealPubLayout.addWidget(treeView)
    treeView.clicked.connect(dirSelected)

    publishButton = QtWidgets.QPushButton('Publish Unreal Asset Bundle', parent=unrealPubWindow)
    publishButton.clicked.connect(confirmPublish)

    curVersLabel =QtWidgets.QLabel(parent=unrealPubWindow)
    unrealPubLayout.addWidget(publishButton)
    unrealPubLayout.addWidget(curVersLabel)
    unrealPubWindow.setLayout(unrealPubLayout)

    # Create the confirm and description window
    unrealPubConfirmWindow = QtWidgets.QWidget()
    unrealPubConfirmWindow.setWindowTitle('Fathom Unreal Asset Bundle Publish Confirm')
    unrealPubConfirmWindow.setMinimumSize(640, 320)
    unrealPubConfirmLayout = QtWidgets.QVBoxLayout()
    unrealPubConfirmWindow.setStyleSheet(style_string)

    unrealEditLabel = QtWidgets.QLabel('Description:', parent=unrealPubConfirmWindow)
    unrealEditLine = QtWidgets.QLineEdit(parent=unrealPubConfirmWindow)
    unrealInfoLabel = QtWidgets.QLabel(parent=unrealPubConfirmWindow)
    confirmButton = QtWidgets.QPushButton('Confirm', parent=unrealPubConfirmWindow)
    confirmButton.clicked.connect(consolidateData)
    unrealPubConfirmLayout.addWidget(unrealEditLabel)
    unrealPubConfirmLayout.addWidget(unrealEditLine)
    unrealPubConfirmLayout.addWidget(unrealInfoLabel)
    unrealPubConfirmLayout.addWidget(confirmButton)
    unrealPubConfirmWindow.setLayout(unrealPubConfirmLayout)

    fillMidWindow()
    #sys.exit(app.exec_())
    unrealPubWindow.show()

    return

