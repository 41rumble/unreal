import unreal
import json, os, sys, pathlib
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

def selectAll():
    global midWindow
    global allSelected

    numRows = midWindow.rowCount()
    allSelected = not allSelected

    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 2)
        checkBox.setChecked(allSelected)
    return

def getPublishedCamVersion(seq, shot):
    maxVersion = ['None'] # a list of versions
    pubPath = productionArea + '/'+ showVars['showName']  + '/pub/'+ showVars['shotArea']  + '/' + seq + '/' + shot + '/cam/'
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
def fillMidWindow():
    global midWindow
    global shotList
    global shotComboBox
    global bottomWindow
    global cams
    global sequence

    midWindow.clear()
    shot = shotComboBox.currentText()
    seq = shot.split('_')[0]

    frame_rate = unreal.FrameRate(numerator=24, denominator=1)

    pubVersions = getPublishedCamVersion(seq, shot)

    midWindow.setColumnCount(3)
    midWindow.setHorizontalHeaderLabels(['Cam', 'Pub Cam Ver', 'Publish/Export'])
    # Set the level first
    f_unrealUtils.setCurrentLevel(seq, shot, 'anm')

    # Find the path to the sequencer, open it and find the cameras in the cam folder
    # Create a temporary sequence in the shot asset folder
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot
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

    # Put the camera bindings into an array that matches the midwindow list
    tmpCams = camFolder.get_child_object_bindings()
    cams = []
    # Need stupid lines of code because Unreal holds on to old bindings
    for c in tmpCams:
        camName = str(c.get_display_name())
        if camName != '':
            cams.append(c)
    midWindow.setRowCount(len(cams))
    rowCount = 0
    for cam in cams:
        camName = str(cam.get_display_name())
        if camName == '':
            print('camName ' + camName)
        midWindow.setItem(rowCount, 0, QtWidgets.QTableWidgetItem(camName))
        # Loop through all the pub versions from high to low checking to see if this camera is in that version
        for vers in pubVersions:
            pubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars[
                'shotArea'] + '/' + seq + '/' + shot + '/cam/' + vers
            camPath = pubPath + '/' + camName + '.fbx'
            if os.path.exists(camPath):
                midWindow.setItem(rowCount, 1, QtWidgets.QTableWidgetItem(vers))
                break
        checkBox = QtWidgets.QCheckBox(parent=midWindow)
        checkBox.setStyleSheet("text-align: center; margin-left:50%; margin-right:50%;")
        midWindow.setCellWidget(rowCount, 2, checkBox)
        rowCount += 1

    return

def doCamExport():
    global camPubConfirmWindow
    global cams
    global bottomWindow
    global camInfoLabel

    shot = shotComboBox.currentText()
    seq = shot.split('_')[0]

    pubVersions = getPublishedCamVersion(seq, shot)
    if pubVersions[0] == 'None':
        pubVersions[0] = '000'
    pubCount = 0

    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 2)
        if checkBox.isChecked():
            pubCount += 1

    if pubCount > 0:
        # Not much error checking, pop up the publish window and go
        camInfoLabel.setText('Publishing ' + str(pubCount) + ' cams to version ' + str(int(pubVersions[0]) + 1).zfill(3))
        camPubConfirmWindow.show()
    else:
        bottomWindow.setText('Nothing to publish')

    return

def doPublish():
    global camPubConfirmWindow
    global cams
    global bottomWindow
    global camInfoLabel
    global camEditLine
    global shotComboBox
    global sequence

    shot = shotComboBox.currentText()
    seq = shot.split('_')[0]

    description = camEditLine.text()
    artistName = artistBox.currentText()

    newDict = {
        'artist': artistName,
        'description': description
    }

    pubVersions = getPublishedCamVersion(seq, shot)
    if pubVersions[0] == 'None':
        pubVersions[0] = '000'
    # Make the publish directory first
    pubPath = productionArea + '/' + showVars['showName'] + '/pub/' + showVars[
                'shotArea'] + '/' + seq + '/' + shot + '/cam/' + str(int(pubVersions[0]) + 1).zfill(3)
    pathlib.Path(pubPath).mkdir(parents=True, exist_ok=True)

    # Go through each checked camera and setup the export options and go go go!
    package_path = '/Game/' + showVars['showName'] + '/' + showVars['shotArea'] + '/' + seq + '/' + shot
    numRows = midWindow.rowCount()
    for row in range(numRows):
        checkBox = midWindow.cellWidget(row, 2)
        if checkBox.isChecked():
            camName = str(cams[row].get_display_name())
            if camName.startswith(seq + '_seqCam'):
                # load the right sequencer
                sequenceAsset = package_path + '/' + camName
                if unreal.EditorAssetLibrary.does_asset_exist(sequenceAsset):
                    camSeq = unreal.load_asset(sequenceAsset)
                    allObj = camSeq.get_possessables()
                    for o in allObj:
                        if o.get_name() == camName:
                            fbxName = pubPath + '/' + camName
                            exportParams = unreal.SequencerExportFBXParams()
                            exportParams.set_editor_property('bindings', [o])
                            exportParams.set_editor_property('fbx_file_name', fbxName)
                            # exportParams.set_editor_property('root_sequence', sequence)
                            exportParams.set_editor_property('sequence', camSeq)
                            exportParams.set_editor_property('world', unreal.EditorLevelLibrary.get_editor_world())

                            success = unreal.SequencerTools.export_level_sequence_fbx(exportParams)
                            if success != True:
                                camInfoLabel.setText('Export for cam ' + camName + ' failed!')
                                break
            else:
                sequenceAsset = package_path + '/' + shot + '_SEQ'
                sequence = unreal.load_asset(sequenceAsset) # Make sure the right sequencer is loaded before each export
                fbxName = pubPath + '/' + camName
                exportParams = unreal.SequencerExportFBXParams()
                exportParams.set_editor_property('bindings', [cams[row]])
                exportParams.set_editor_property('fbx_file_name', fbxName)
                #exportParams.set_editor_property('root_sequence', sequence)
                exportParams.set_editor_property('sequence', sequence)
                exportParams.set_editor_property('world', unreal.EditorLevelLibrary.get_editor_world())

            success = unreal.SequencerTools.export_level_sequence_fbx(exportParams)
            if success != True:
                camInfoLabel.setText('Export for cam ' + camName + ' failed!')
                break

    if row == numRows-1:
        # Write out the json
        # Serializing json
        json_object = json.dumps(newDict, indent=4)
        # Writing to sample.json
        jsonPath = pubPath + '/notes.json'
        with open(jsonPath, "w") as outfile:
            outfile.write(json_object)
        camPubConfirmWindow.hide()
        fillMidWindow()
        bottomWindow.setText('Cameras successfully published')
    return
def setupGUI():
    global seqList
    global shotList
    global shotComboBox
    global mainWindow
    global midWindow
    global bottomWindow
    global allSelected
    global camPubConfirmWindow
    global camInfoLabel
    global camEditLine
    global artistBox

    allSelected = False

    # Have to put these 3 lines in front of any PySide2 GUI code so it hooks into the Unreal event loop
    # otherwise UE5 will crash
    app = None
    if not QtWidgets.QApplication.instance():
        app = QtWidgets.QApplication(sys.argv)

    # Get the sequence from the unreal working file
    project_dir = unreal.Paths.get_project_file_path()
    tokens = project_dir.split('/')
    seq = tokens[4]

    # Main
    fixedFont = QtGui.QFont()
    fixedFont.setFamily('Courier')
    fixedFont.setFixedPitch(True)
    fixedFont.setStyleHint(QtGui.QFont.Monospace)

    mainWindow = QtWidgets.QWidget()
    mainWindow.setFont(fixedFont)
    mainLayout = QtWidgets.QVBoxLayout()
    mainWindow.setWindowTitle('Fathom Unreal Camera Publisher')
    mainWindow.setMinimumSize(640, 480)

    #style_string = pyqtcss.get_style("dark_blue")
    #mainWindow.setStyleSheet(style_string)

    # Top
    topWindow = QtWidgets.QWidget(parent=mainWindow)
    topLayout = QtWidgets.QHBoxLayout()
    selectAllButton = QtWidgets.QPushButton('Select All', parent=mainWindow)
    selectAllButton.clicked.connect(selectAll)
    shotComboBox = QtWidgets.QComboBox(parent=topWindow)
    shotComboBox.addItems(list(shotList[seq].keys()))
    shotComboBox.currentIndexChanged.connect(fillMidWindow)

    # Mid
    midWindow = QtWidgets.QTableWidget(parent=mainWindow)
    midWindow.verticalHeader().setVisible(False)
    delegate = AlignDelegate(midWindow)
    midWindow.setItemDelegate(delegate)
    midWindow.setEditTriggers(QtWidgets.QTableWidget.NoEditTriggers)

    importCamButton = QtWidgets.QPushButton('Export Selected Cams', parent=topWindow)
    importCamButton.clicked.connect(doCamExport)


    topLayout.addWidget(shotComboBox)
    topLayout.addWidget(selectAllButton)
    topLayout.addWidget(importCamButton)
    topWindow.setLayout(topLayout)

    # Mid - a list of the shots with the ability to multiselect

    # Bottom
    bottomWindow = QtWidgets.QLabel(parent=mainWindow)

    fillMidWindow()
    mainLayout.addWidget(topWindow)
    mainLayout.addWidget(midWindow)
    mainLayout.addWidget(bottomWindow)
    mainWindow.setLayout(mainLayout)
    mainWindow.show()

    # Create a publish notes confirmation window

    # Create the confirm and description window
    camPubConfirmWindow = QtWidgets.QWidget()
    camPubConfirmWindow.setWindowTitle('Fathom Camera Publish Confirm')
    camPubConfirmWindow.setMinimumSize(640, 240)
    camPubConfirmWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
    camPubConfirmWindow.setStyleSheet(style_string)

    camPubConfirmLayout = QtWidgets.QVBoxLayout()

    artistBox = QtWidgets.QComboBox(parent=camPubConfirmWindow)
    artistBox.addItems(list(users.keys()))

    camEditLabel = QtWidgets.QLabel('Description:', parent=camPubConfirmWindow)
    camEditLine = QtWidgets.QLineEdit(parent=camPubConfirmWindow)
    camInfoLabel = QtWidgets.QLabel(parent=camPubConfirmWindow)
    confirmButton = QtWidgets.QPushButton('Confirm', parent=camPubConfirmWindow)
    confirmButton.clicked.connect(doPublish)
    camPubConfirmLayout.addWidget(artistBox)
    camPubConfirmLayout.addWidget(camEditLabel)
    camPubConfirmLayout.addWidget(camEditLine)
    camPubConfirmLayout.addWidget(camInfoLabel)
    camPubConfirmLayout.addWidget(confirmButton)
    camPubConfirmWindow.setLayout(camPubConfirmLayout)

    return

def runMe():
    loadJsons()

    # Build the GUI to select the version of the layout to import

    setupGUI()

    return

