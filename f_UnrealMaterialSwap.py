import unreal
from PySide6.QtWidgets import *
from PySide6 import QtCore
import os
import sys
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

sys.path.insert(1, productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['toolsArea'])
import pyqtcss

editorUtilityLibrary = unreal.EditorUtilityLibrary
editorAssetLibrary = unreal.EditorAssetLibrary

def assembleData(selectedMats):
    allData = {}

    index = 0
    for mat in selectedMats:
        mat = str(mat)
        matName = os.path.split(mat)[1].split(".")[0]
        matPath = mat.split("<Object '")[1].split(".")[0]
        matAsset = editorAssetLibrary.load_asset(matPath)

        currMatData = {
            "name": matName,
            "path": matPath,
            "asset": matAsset
        }
        if index == 0:
            allData["Material_A"] = currMatData
        else:
            allData["Material_B"] = currMatData

        index = index + 1

    # Get Data of Object
    objectName = allData['Material_A']['path'].split("/")[-4]
    objectPath = allData['Material_A']['path'].split("/" + allData['Material_A']['name'])[0].replace("shd", "mdl") + "/"
    latestVer = editorAssetLibrary.list_assets(objectPath)[0].split("/")[9]
    objectPath = objectPath + latestVer + "/" + objectName
    objectAsset = editorAssetLibrary.load_asset(objectPath)

    currObject = {
        "name": objectName,
        "path": objectPath,
        "asset": objectAsset
    }

    allData["Object"] = currObject
    return allData


def consolidateData():
    global selectedMatCombo
    global swapCombo
    global selectedMats

    matA = selectedMatCombo.currentText()
    matB = swapCombo.currentText()

    selectedMats = unreal.Array(unreal.Object)

    selectedMats.append(assetShadersDict[matA]['asset'])
    selectedMats.append(fathomShaderDicts[matB]['asset'])

    swapMaterial(selectedMats, 0)


def swapMaterial(selectedMats, isBatch):
    global selectedMatCombo
    global swapCombo
    global assetShadersDict
    global fathomShaderDicts

    # Assemble Data
    allData = assembleData(selectedMats)

    # Get Material Index in the Object
    print(allData['Material_A']['name'])

    sm_component = unreal.StaticMeshComponent()
    sm_component.set_static_mesh(allData['Object']['asset'])
    matSlotNames = unreal.StaticMeshComponent.get_material_slot_names(sm_component)

    matElements = {} # Collect all material names and their index on the object
    for i in range(len(matSlotNames)):
        currMat = sm_component.get_material(i)
        currMatName = os.path.split(str(currMat))[1].split(".")[0]
        currIndex = i

        currDict = {
            'asset': currMat,
            'name': currMatName,
            'index': currIndex
        }

        matElements[currMatName] = currDict

    # Get Material Index
    materialIndex = matElements[allData['Material_A']['name']]['index'] # Holy fuck this feels like such a shady way of doing this. I feel like I'm shooting myself in the foot by using Dictionaries for everything.

    # Rename Material A
    editorAssetLibrary.rename_asset(allData["Material_A"]["path"], allData["Material_A"]["path"] + "_temp")

    # Duplicate Material B
    editorAssetLibrary.duplicate_asset(allData['Material_B']['path'], allData['Material_A']["path"])

    # Set The New Material
    allData["Object"]["asset"].set_material(materialIndex, editorAssetLibrary.load_asset(allData['Material_A']['path'])) # This points to Material B which now lives as the former Material A

    # Delete Material A
    editorAssetLibrary.delete_asset(allData["Material_A"]["path"] + "_temp")

    if isBatch == 0:
        uAssetImportWindow.hide()


def fillWindows():
    global selectedMatCombo
    global swapCombo
    global assetShadersDict
    global fathomShaderDicts

    # ASSET SHADERS
    selectedMat = editorUtilityLibrary.get_selected_assets()[0]
    selectedMatName = os.path.split(str(selectedMat))[1].split(".")[0]

    shaderPath = editorAssetLibrary.get_path_name_for_loaded_asset(selectedMat)
    shaderPath = os.path.split(shaderPath)[0]

    assetShaders = editorAssetLibrary.list_assets(shaderPath)

    assetShadersDict = {}
    assetShaderNames = []
    for i in assetShaders:
        shaderName = i.split("/shd/")[1].split(".")[0]
        shaderPath = i.split(".")[0]

        assetShaderNames.append(shaderName)

        currShader = {
            'name': shaderName,
            'shaderPath': shaderPath,
            'asset': editorAssetLibrary.load_asset(shaderPath)
        }

        assetShadersDict[shaderName] = currShader

    selectedMatCombo.addItems(assetShaderNames)


    nameIndex = assetShaderNames.index(selectedMatName)
    selectedMatCombo.setCurrentIndex(nameIndex)


    # SHADER LIBRARY
    fathomShaderPath = "/Game/fathom/fathomAssetContent/shaderLibrary/materials/"
    fathomShaders = editorAssetLibrary.list_assets(fathomShaderPath)

    fathomShaderDicts = {}
    fathomShaderNames = []
    for i in fathomShaders:
        shaderName = os.path.split(i)[1].split(".")[0]
        shaderPath = i.split(".")[0]

        fathomShaderNames.append(shaderName)

        currShader = {
            'name': shaderName,
            'shaderPath': shaderPath,
            'asset': editorAssetLibrary.load_asset(shaderPath)
        }

        fathomShaderDicts[shaderName] = currShader

    swapCombo.addItems(fathomShaderNames)






def runMe():
    global uAssetImportWindow
    global versionList
    global midWindow
    global midWindowLayout
    global itemLayouts
    global projPath
    global curVersLabel
    global selectedMatCombo
    global swapCombo

    selectedMats = editorUtilityLibrary.get_selected_assets()

    if len(selectedMats) == 0:
        return
    elif len(selectedMats) > 1:
        return
    if "/shd/" not in str(selectedMats[0]):
        return


    app = None
    if not QApplication.instance():
        app = QApplication(sys.argv)
        style_string = pyqtcss.get_style("dark_blue")
        app.setStyleSheet(style_string)

    uAssetImportWindow = QWidget()
    uAssetImportWindow.setWindowTitle('Fathom Unreal Shader Swap')
    uAssetImportWindow.setMaximumSize(1000, 100)
    uAssetImportWindow.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
    uAssetImportLayout = QVBoxLayout()
    style_string = pyqtcss.get_style("dark_blue")
    uAssetImportWindow.setStyleSheet(style_string)
    uAssetImportWindow.show()

    # Top Window
    topWindow = QWidget()
    topLayout = QHBoxLayout()

    selectedMatLabel = QLabel("Selected Shader: ")
    selectedMatLabel.setMaximumWidth(90)
    selectedMatCombo = QComboBox()
    swapLabel = QLabel("Swap With: ")
    swapLabel.setMaximumWidth(60)
    swapCombo = QComboBox()

    topLayout.addWidget(selectedMatLabel)
    topLayout.addWidget(selectedMatCombo)
    topLayout.addWidget(swapLabel)
    topLayout.addWidget(swapCombo)
    topWindow.setLayout(topLayout)

    # Swap Button
    swapButton = QPushButton('Swap Materials', parent=uAssetImportWindow)
    swapButton.clicked.connect(consolidateData)


    uAssetImportLayout.addWidget(topWindow)
    uAssetImportLayout.addWidget(swapButton)
    uAssetImportWindow.setLayout(uAssetImportLayout)
    uAssetImportWindow.show()
    unreal.parent_external_window_to_slate(uAssetImportWindow.winId())

    fillWindows()

    return



#swapMaterial()
runMe()

