import unreal
import os
import sys


def doImport(sourcePath, destPath, replaceExisting, currentVersionPath) :
    import json
    import sys
    sys.path.insert(1, "X:/RUR/admin/pipelineTools/unreal/") #TODO - Nativise this

    AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
    EditorLibrary = unreal.EditorAssetLibrary()
    import_tasks = []

    doMultiSetup = 0
    pubNotesPath = sourcePath + "/notes.json"
    if os.path.exists(pubNotesPath):
        with open(pubNotesPath, 'r') as f:
            jsonString = f.read()
        pubNotes = json.loads(jsonString)
        print("Status: Notes has been picked up")
    
        try:
            matMultiDict = pubNotes['matMultiSetup']
            doMultiSetup = 1
            print("Status: Multi Activated")
        except:
            doMultiSetup = 0
            print("Status: Multi Remains Off")




    for fname in os.listdir(sourcePath):
        if fname.endswith('.tif') or fname.endswith('.bmp') or fname.endswith('.jpg') or fname.endswith('.png') or \
                fname.endswith('.hdr') or fname.endswith('.exr'):
            AssetImportTask = unreal.AssetImportTask()
            AssetImportTask.set_editor_property('automated', True)
            AssetImportTask.set_editor_property('filename', sourcePath + '/' + fname)
            AssetImportTask.set_editor_property('destination_path', currentVersionPath)
            AssetImportTask.set_editor_property('replace_existing', True)
            # if replaceExisting:
            #    AssetImportTask.set_editor_property('replace_existing_settings ', False)
            AssetImportTask.set_editor_property('save', True)
            import_tasks.append(AssetImportTask)

    AssetTools.import_asset_tasks(import_tasks)

    # Change Compression Setting on MRAO
    destList = unreal.EditorAssetLibrary.list_assets(destPath)

    for texture in destList:
        asset = unreal.EditorAssetLibrary.load_asset(texture.split(".")[0])
        asset.set_editor_property("virtual_texture_streaming", False)
        if "_MRAO" in texture.upper() or "_grime" in texture.lower() or "_mask" in texture.lower():
            TextureCompressionSettings = unreal.TextureCompressionSettings.TC_MASKS
            asset.set_editor_property("compression_settings", TextureCompressionSettings)

    # Rename Directory
    EditorLibrary.rename_directory(currentVersionPath, destPath)

    # Save Directory
    EditorLibrary.save_directory(destPath, only_if_is_dirty=False)

    '''### Automatically Apply Tex to Shaders if Applicable ###
    shdPath = destPath.split("tex/")[0] + "shd/"
    texPath = destPath

    if unreal.EditorAssetLibrary.does_directory_exist(shdPath):
        shdContents = unreal.EditorAssetLibrary.list_assets(shdPath)
        if len(shdContents) != 0:
            # Get Texture Data
            allTex = unreal.EditorAssetLibrary.list_assets(texPath)
            allTexDict = {}
            for tex in allTex: # This will handle all of matBasic but only GRIME and MASK of matMulti
                texPath = tex
                texName = tex.split("/")[-1].split(".")[0]
                texOwner = ("_").join(texName.split("_")[:-1]).split("T_")[1]
                texType = texName.split("_")[-1]
                texAsset = unreal.EditorAssetLibrary.load_asset(texPath)
                texMatType = texName.split("_")[-2]

                currTexDict = {
                    'name': texName.lower(),
                    'path': texPath.lower(),
                    'owner': texOwner.lower(),
                    'type': texType.lower(),
                    'asset': texAsset,
                    'matType': texMatType.lower()
                }

                allTexDict[texName] = currTexDict

            # Assign Textures to Shaders
            allShaders = unreal.EditorAssetLibrary.list_assets(shdPath)

            if doMultiSetup == 1:
                texLibrary = "/Game/fathom/fathomAssetContent/shaderLibrary/textures"
                texLayers = ["A", "B", "C", "D"]
                for currShader in allShaders:
                    currShaderAsset = unreal.EditorAssetLibrary.load_asset(currShader)
                    currShaderName = currShader.split("/")[-1].split(".")[0]

                    try:
                        currMulti = matMultiDict[currShaderName]
                    except: # If Exception, it's because this shader didn't actually have a defined matMulti setup
                        continue

                    if currMulti['method'] == "Textures": # If Texture Set was Assigned Textures
                        for layer in texLayers:

                            currTexCat = currMulti["tex" + layer + "Cat"]
                            currTexName = currMulti["tex" + layer + "Name"]


                            if currTexCat == "None" or currTexName == "":
                                continue

                            currTexLibrary = texLibrary + "/" + currTexCat + "/" + currTexName
                            currTextures = unreal.EditorAssetLibrary.list_assets(currTexLibrary)

                            for texture in currTextures:
                                texName = str(texture).split("/")[-1].split(".")[0]
                                texType = texName.split("_")[-1]
                                texAsset = unreal.EditorAssetLibrary.load_asset(str(texture))
                                parameter = layer + "_layer" +  texType

                                unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(currShaderAsset, texType + "_layer" + layer, texAsset)
                    else: # If Texture Set was Assigned Preset Shaders
                        import f_UnrealMaterialSwap

                        shaderLibrary = "/Game/fathom/fathomAssetContent/shaderLibrary/materials"
                        currShaderCat = currMulti['shaderCat']
                        currShaderClass = currMulti['shaderCatClass']

                        if currShaderCat == "None":
                            continue

                        matA = currShaderAsset

                        matBPath = shaderLibrary + "/" + currMulti['shaderCat'] + "/" + currMulti['shaderCatClass'] + '/' + currMulti['shaderName']
                        matB = unreal.EditorAssetLibrary.load_asset(matBPath)

                        selectedMats = unreal.Array(unreal.Object)
                        selectedMats.append(matA)
                        selectedMats.append(matB)

                        f_UnrealMaterialSwap.swapMaterial(selectedMats, 1)


            for currShader in allShaders:
                currShaderAsset = unreal.EditorAssetLibrary.load_asset(currShader)
                currShaderName = currShader.split("/")[-1].split(".")[0]
                # if "matBasic" not in currShaderName: # Automated Shader Assignments only supports matBasic.... for now.... I hope!
                # continue

                # Assign Corresponding Textures to Appropriate Shader
                for currTex in list(allTexDict.keys()):
                    if allTexDict[currTex]['owner'] == currShaderName:
                        unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(
                            currShaderAsset, allTexDict[currTex]['type'], allTexDict[currTex]['asset'])

            unreal.EditorAssetLibrary.save_directory(shdPath, only_if_is_dirty=False)'''

    return