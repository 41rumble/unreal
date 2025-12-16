import unreal
import json
import os
import sys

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

sys.path.insert(1,
                productionArea + '/' + showVars['showName'] + '/' + showVars['adminArea'] + '/' + showVars['toolsArea'])
import pyqtcss

typeToDisk = {'Character': 'chr', 'Prop': 'prp', 'Set': 'set', 'Environment': 'env', 'Vehicle': 'vhl',
              'Weapon': 'wep', 'HDR': 'hdr', 'Shader': 'shd', 'Vegetation': 'veg'}
diskToType = {'chr': 'Character', 'prp': 'Prop', 'set': 'Set', 'env': 'Environment', 'vhl': 'Vehicle',
              'wep': 'Weapon', 'hdr': 'HDR', 'shd': 'Shader', 'veg': 'Vegetation'}

assetDepartments = ['mdl', 'tex', 'rig', 'grm']

currentVersion = None

fathomTools = "X:/RUR/admin/pipelineTools/unreal"
sys.path.insert(1, fathomTools)
sys.path.insert(1, fathomTools + '/site-packages')

import f_AssetImport
import f_ABPublisher


mdlImport = 0
texImport = 0

def loadJsons():
    global users
    global typesAndCats
    global assetsByID
    global assetVersions
    global typesList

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

    return




### START ###
currProjAsset = {}

editor = unreal.EditorAssetLibrary()
path = "/Game/RUR/assets/"
list_assets = editor.list_assets(path)

if len(list_assets) != 0:
    asset = list_assets[0]
    chunks = asset.split("/")

    assetName = chunks[6]
    assetType = diskToType[chunks[4]]
    assetCat = chunks[5]
    unrealCurrVersion = chunks[7]
else: # No files in list at all? This must be the first import! We have other methods of grabbing this information
    projPath = unreal.Paths.get_project_file_path()

    chunks = projPath.split("/")
    assetName = chunks[6]
    assetType = diskToType[chunks[4]]
    assetCat = chunks[5]
    unrealCurrVersion = editor.list_assets(path, False, True)[0]


mdlAsset = 0
texAsset = 0

if list_assets != 0: # Iterating for a New Version
    for asset in list_assets:
        if "mdl" in asset:
            mdlAsset = 1
            mdlChunks = asset.split("/")
            mdlCurrVer = mdlChunks[9]

            # Check if New Model Version Available
            mdlPubPath = productionArea + "/" + showVars['showName'] + "/" + showVars['pubArea'] + "/" + showVars[
                'assetArea'] + "/" + typeToDisk[assetType] + "/" + assetCat + "/" + assetName + "/mdl/"
            allVers = os.listdir(mdlPubPath)
            mdlLatestVer = allVers[-1]
            if int(mdlCurrVer) < int(mdlLatestVer): # New Version Available! Import!
                f_AssetImport.doImport(typeToDisk[assetType], assetCat, assetName, "mdl", mdlLatestVer, mdlCurrVer, 1)
                mdlImport = 1

        if "tex" in asset:
            texAsset = 1
            texChunks = asset.split("/")
            texCurrVer = texChunks[9]

            # Check if New Model Version Available
            texPubPath = productionArea + "/" + showVars['showName'] + "/" + showVars['pubArea'] + "/" + showVars[
                'assetArea'] + "/" + typeToDisk[assetType] + "/" + assetCat + "/" + assetName + "/tex/"
            allVers = os.listdir(texPubPath)
            texLatestVer = allVers[-1]

            if int(texCurrVer) < int(texLatestVer):  # New Version Available! Import!
                f_AssetImport.doImport(typeToDisk[assetType], assetCat, assetName, "tex", texLatestVer, texCurrVer, 1)
                texImport = 1

            break


if mdlAsset == 0: # No MDL in scene at all, this must be a first time import
    mdlCurrVer = None
    # Check if New Model Version Available
    mdlPubPath = productionArea + "/" + showVars['showName'] + "/" + showVars['pubArea'] + "/" + showVars[
        'assetArea'] + "/" + typeToDisk[assetType] + "/" + assetCat + "/" + assetName + "/mdl/"
    allVers = os.listdir(mdlPubPath)

    if len(allVers) != 0: # Make sure there is a version to source, otherwise we skip
        mdlLatestVer = allVers[-1]
        f_AssetImport.doImport(typeToDisk[assetType], assetCat, assetName, "mdl", mdlLatestVer, mdlCurrVer, 1)
        mdlImport = 1
        mdlAsset = 1

if texAsset == 0: # No TEX in scene at all, this must be a first time import
    texCurrVer = None
    # Check if New Model Version Available
    texPubPath = productionArea + "/" + showVars['showName'] + "/" + showVars['pubArea'] + "/" + showVars[
        'assetArea'] + "/" + typeToDisk[assetType] + "/" + assetCat + "/" + assetName + "/tex/"
    allVers = os.listdir(texPubPath)

    if len(allVers) != 0: # Make sure there is a version to source, otherwise we skip
        texLatestVer = allVers[-1]
        f_AssetImport.doImport(typeToDisk[assetType], assetCat, assetName, "tex", texLatestVer, texCurrVer, 1)
        texImport = 1
        texAsset = 1



if texImport == 1: # Get Latest Tex Notes
    texPubPath = texPubPath + texLatestVer + "/notes.json"
    latestPub = texPubPath

if mdlImport == 1: # Get Latest Mdl Notes
    mdlPubPath = mdlPubPath + mdlLatestVer + "/notes.json"
    latestPub = mdlPubPath

if mdlImport == 1 and texImport == 1: # If Both Depts have new versions, find latest publish between both
    texTime = os.path.getmtime(texPubPath)
    mdlTime = os.path.getmtime(mdlPubPath)

    if texTime > mdlTime:
        latestPub = texPubPath
    else:
        latestPub = mdlPubPath

with open(latestPub, 'r') as f:
    jsonString = f.read()
latestPubJson = json.loads(jsonString)

user = latestPubJson['artist']
description = "Automated Batch Bundle Test"

### Don't Publish. But we'll keep the code I guess ###
'''if mdlAsset == 1: #If there's no model, we won't bother bundling and publishing
    f_ABPublisher.publishUnrealAB(assetType, assetCat, assetName, 1, user, description, 1)'''











