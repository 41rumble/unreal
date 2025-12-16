import unreal
import os

def doImport(sourcePath, destPath, replaceExisting) :
    AssetTools = unreal.AssetToolsHelpers.get_asset_tools()
    import_tasks = []

    for fname in os.listdir(sourcePath):
        if fname.endswith('.abc'):
            AssetImportTask = unreal.AssetImportTask()
            AssetImportTask.set_editor_property('automated', True)
            AssetImportTask.set_editor_property('filename', sourcePath + '/' + fname)
            AssetImportTask.set_editor_property('destination_path', destPath)
            AssetImportTask.set_editor_property('replace_existing', replaceExisting)
            AssetImportTask.set_editor_property('save', True)


            conversionSettings = unreal.GroomConversionSettings(rotation=[90.0, 0.0, 0.0],
                                                                scale=[1.0, -1.0, 1.0])  # maya to unreal diffs
            options = unreal.GroomImportOptions()
            options.set_editor_property('conversion_settings', conversionSettings)

            #groomData = unreal.GroomAssetImportData(options)  # this part is critical, you have to pass in the options into the GroomAssetImportData object

            #AssetImportTask.set_editor_property('options', groomData)
            AssetImportTask.set_editor_property('options', options) # according to user DW_MaxR, we should just pass the options directly in

            import_tasks.append(AssetImportTask)

    AssetTools.import_asset_tasks(import_tasks)
