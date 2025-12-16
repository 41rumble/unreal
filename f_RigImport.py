import unreal

def doImport(sourcePath, destPath, destName, replaceExisting=True) :


    AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
    AssetImportTask = unreal.AssetImportTask()

    AssetImportTask.set_editor_property('automated', True)
    AssetImportTask.set_editor_property('destination_path', destPath)
    AssetImportTask.set_editor_property('destination_name', destName)
    AssetImportTask.set_editor_property('filename', sourcePath)
    AssetImportTask.set_editor_property('replace_existing', replaceExisting)
    AssetImportTask.set_editor_property('save', True)

    options = unreal.FbxImportUI()
    options.set_editor_property("import_animations", False)
    options.set_editor_property("import_materials", True)
    options.set_editor_property("import_textures", False)
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_as_skeletal", True)
    options.set_editor_property("create_physics_asset", True)

    skelImportOptions = unreal.FbxSkeletalMeshImportData()
    skelImportOptions.set_editor_property("import_morph_targets", True)
    options.skeletal_mesh_import_data = skelImportOptions

    texture_data = unreal.FbxTextureImportData()
    texture_data.set_editor_property("base_material_name", unreal.SoftObjectPath(
        '/Game/fathom/fathomAssetContent/assets/materials/masters/matBasic/MI_matBasic'))
    options.set_editor_property("texture_import_data", texture_data)



    AssetImportTask.set_editor_property('options', options)

    AssetTools.import_asset_tasks([AssetImportTask])

