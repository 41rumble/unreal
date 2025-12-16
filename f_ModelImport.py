import unreal
import socket

def applyPreExistingMats(uAssetPath, slotNames):

    '''uAssetName = uAssetPath.split("/")[-1]
    uAssetObject = unreal.EditorAssetLibrary.load_asset(uAssetPath)
    shaderPath = uAssetPath.split("/mdl")[0] + "/shd/"


    if unreal.EditorAssetLibrary.does_directory_exist(shaderPath) == 0:
        unreal.EditorAssetLibrary.make_directory(shaderPath)



    shaderAssets = unreal.EditorAssetLibrary.list_assets(shaderPath)
    existingShaders = {}
    if len(shaderAssets) != 0:

        for shader in shaderAssets:
            shaderName = shader.split("/")[-1].split(".")[0]
            shaderPath = shader.split(".")[0]
            shaderAsset = unreal.EditorAssetLibrary.load_asset(shaderPath)

            currShader = {
                "name": shaderName.lower(),
                'path': shaderPath.lower(),
                'asset': shaderAsset
            }

            existingShaders[shaderName] = currShader

    index = 0
    for material in slotNames:
        if str(material).lower() in list(existingShaders.keys()): # If Shader exists, delete from import directory
            uAssetObject.set_material(index, existingShaders[str(material.lower())]['asset'])
            importedShader = ("/").join(uAssetPath.split("/")[:-1]) + "/" + str(material).lower()
            unreal.EditorAssetLibrary.delete_asset(importedShader)
        else: # If it doesn't exist, move into Shader Directory
            importedShaderDir = ("/").join(uAssetPath.split("/")[:-1]) + "/" + str(material).lower()
            importedShaderName = importedShaderDir.split("/")[-1].split(".")[0]
            newShaderDir = importedShaderDir.split("/mdl/")[0] + "/shd/" + importedShaderName
            unreal.EditorAssetLibrary.rename_asset(importedShaderDir, newShaderDir)




        index = index + 1'''


def doImport(sourcePath, destPath, destName, isNanite=False, replaceExisting=True) :
    print("I was here the whole time!!!!!!!!")
    AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
    AssetImportTask = unreal.AssetImportTask()

    AssetImportTask.set_editor_property('automated', True)
    AssetImportTask.set_editor_property('destination_path', destPath)
    AssetImportTask.set_editor_property('destination_name', destName)
    AssetImportTask.set_editor_property('filename', sourcePath)
    AssetImportTask.set_editor_property('replace_existing', replaceExisting)
    AssetImportTask.set_editor_property('save', True)


    static_mesh_data = unreal.FbxStaticMeshImportData()
    static_mesh_data.set_editor_property("build_nanite", isNanite)
    static_mesh_data.set_editor_property("combine_meshes", True)

    texture_data = unreal.FbxTextureImportData()
    texture_data.set_editor_property("base_material_name", unreal.SoftObjectPath('/Game/fathom/fathomAssetContent/assets/materials/masters/matBasic/matBasic')) # TODO:// Put this back when shader is ready

    options = unreal.FbxImportUI()
    options.set_editor_property("static_mesh_import_data", static_mesh_data)
    options.set_editor_property("texture_import_data", texture_data)

    AssetImportTask.set_editor_property('options', options)

    AssetTools.import_asset_tasks([AssetImportTask])


    # Apply Existing Shaders (Typically only executed if this is a reimport)
    uAssetPath = destPath + '/' + destName
    shaderPath = uAssetPath.split("/mdl")[0] + "/shd/"
    asset = unreal.EditorAssetLibrary.load_asset(uAssetPath)

    sm_component = unreal.StaticMeshComponent()
    sm_component.set_static_mesh(asset)
    matSlotNames = unreal.StaticMeshComponent.get_material_slot_names(sm_component)

    applyPreExistingMats(uAssetPath, matSlotNames)
    unreal.EditorAssetLibrary.save_directory(destPath, only_if_is_dirty=False)
    unreal.EditorAssetLibrary.save_directory(shaderPath, only_if_is_dirty=False)

    '''### Automatically Apply Shaders if Applicable ###
    shdPath = destPath.split("mdl/")[0] + "shd/"
    texPath = destPath.split("mdl/")[0] + "tex/"


    shdContents = unreal.EditorAssetLibrary.list_assets(shdPath)
    if len(shdContents) != 0:

        # Reassign Instance
        allShaders = unreal.EditorAssetLibrary.list_assets(shdPath)

        for currShader in allShaders:
            currShaderAsset = unreal.EditorAssetLibrary.load_asset(currShader)
            currShaderName = currShader.split("/")[-1].split(".")[0]

            # Reassign Instance Parent
            matInstanceType = currShaderName.split("_")[-1]
            if matInstanceType == "matMulti":
                parentInstancePath = '/Game/fathom/fathomAssetContent/assets/materials/masters/matMultiUV/matMultiUV'
                parentInstanceAsset = unreal.EditorAssetLibrary.load_asset(parentInstancePath)
                unreal.MaterialEditingLibrary.set_material_instance_parent(currShaderAsset, parentInstanceAsset)



        if unreal.EditorAssetLibrary.does_directory_exist(texPath):
            # Get Texture Data
            allTex = unreal.EditorAssetLibrary.list_assets(texPath)
            if len(allTex) != 0:
                texPath = ("_").join(allTex[0].split("/")[:-1])


                allTexDict = {}
                for tex in allTex:
                    texPath = tex
                    texName = tex.split("/")[-1].split(".")[0]
                    texOwner = ("_").join(texName.split("_")[:-1]).split("T_")[1]
                    texType = texName.split("_")[-1]
                    texAsset = unreal.EditorAssetLibrary.load_asset(texPath)
                    texMatType = texName.split("_")[-2]

                    currTexDict = {
                        'name': texName,
                        'path': texPath,
                        'owner': texOwner,
                        'type': texType,
                        'asset': texAsset,
                        'matType': texMatType
                    }

                    allTexDict[texName] = currTexDict

                # Get Shader Data
                allShaders = unreal.EditorAssetLibrary.list_assets(shdPath)

                for currShader in allShaders:
                    currShaderAsset = unreal.EditorAssetLibrary.load_asset(currShader)
                    currShaderName = currShader.split("/")[-1].split(".")[0]

                    # Assign Corresponding Textures to Appropriate Shader
                    for currTex in list(allTexDict.keys()):
                        if allTexDict[currTex]['matType'] == "matBasic":  # Auto Tex Assignment only supports matBasic... for now... I hope
                            if allTexDict[currTex]['owner'] == currShaderName:
                                unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(currShaderAsset, allTexDict[currTex]['type'], allTexDict[currTex]['asset'])
                        else:
                            continue

            unreal.EditorAssetLibrary.save_directory(shdPath, only_if_is_dirty=False)'''




