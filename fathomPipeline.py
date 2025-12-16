import unreal
def f_createPipelineMenu() :
    menus = unreal.ToolMenus.get()
    mainMenu = menus.find_menu("LevelEditor.MainMenu")

    pipeMenu = mainMenu.add_sub_menu(mainMenu.get_name(), "Fathom Tools", "Fathom Tools", "FathomTools")

    ABManager = unreal.ToolMenuEntry(
        name = "AB Manager",
        type = unreal.MultiBlockType.MENU_ENTRY,
        insert_position = unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.FIRST)
    )

    ABManager.set_label("AB Manager")
    ABManager.set_tool_tip("Imports assets into the Asset Bundle")
    ABManager.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type = "AB Manager", string=("import f_AssetImport; f_AssetImport.runMe()"))

    pipeMenu.add_menu_entry("AB Manager", ABManager)

    ABPublisher = unreal.ToolMenuEntry(
        name="AB Publisher",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.FIRST)
    )

    ABPublisher.set_label("AB Publisher")
    ABPublisher.set_tool_tip("Publishes Asset Bundles")
    ABPublisher.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="AB Publisher",
                                 string=("import f_ABPublisher; f_ABPublisher.runMe()"))

    pipeMenu.add_menu_entry("AB Publisher", ABPublisher)

    LimboTool = unreal.ToolMenuEntry(
        name="Limbo Tool",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.FIRST)
    )

    LimboTool.set_label("Limbo Tool")
    LimboTool.set_tool_tip("Tool to Build and Publish Limbo Levels and Sequencers")
    LimboTool.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Limbo Tool",
                                   string=("import f_buildLimbo; f_buildLimbo.runMe()"))

    pipeMenu.add_menu_entry("Limbo Tool", LimboTool)

    ShotImport = unreal.ToolMenuEntry(
        name="Shot Import",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    ShotImport.set_label("Shot Import")
    ShotImport.set_tool_tip("Imports Shot into current sequence")
    ShotImport.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Shot Import",
                                  string=("import f_UnrealShotImport; f_UnrealShotImport.runMe()"))

    pipeMenu.add_menu_entry("Shot Import", ShotImport)

    CamImport = unreal.ToolMenuEntry(
        name="Cam Import",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    CamImport.set_label("Cam Import")
    CamImport.set_tool_tip("Imports Cam into current sequence")
    CamImport.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Cam Import",
                                 string=("import f_UnrealCamImport; f_UnrealCamImport.runMe()"))

    pipeMenu.add_menu_entry("Cam Import", CamImport)


    LayoutImport = unreal.ToolMenuEntry(
        name="Cam Publish",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    LayoutImport.set_label("Cam Publish")
    LayoutImport.set_tool_tip("Publishes a shot's cameras")
    LayoutImport.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Layout Import",
                                 string=("import f_UnrealCamExport; f_UnrealCamExport.runMe()"))

    pipeMenu.add_menu_entry("Layout Import", LayoutImport)


    LightTool = unreal.ToolMenuEntry(
        name="Lighting Tool",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    LightTool.set_label("Lighting Tool")
    LightTool.set_tool_tip("Unreal Lighting and FX Tool")
    LightTool.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Lighting Tool",
                                 string=("import f_UnrealLightingTool; f_UnrealLightingTool.runMe()"))

    pipeMenu.add_menu_entry("Lighting Tool", LightTool)

    Plates_On = unreal.ToolMenuEntry(
        name="Image Plates On",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    Plates_On.set_label("Image Plates On")
    Plates_On.set_tool_tip("Turn all image plates on - not hidden in game")
    Plates_On.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Image Plates On",
                                 string=("import f_ImagePlatesOnOff; f_ImagePlatesOnOff.ImagePlatesOn()"))

    pipeMenu.add_menu_entry("Image Plates On", Plates_On)

    Plates_Off = unreal.ToolMenuEntry(
        name="Image Plates On",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    Plates_Off.set_label("Image Plates Off")
    Plates_Off.set_tool_tip("Turn all image plates off - hidden in game")
    Plates_Off.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Image Plates Off",
                                 string=("import f_ImagePlatesOnOff; f_ImagePlatesOnOff.ImagePlatesOff()"))

    pipeMenu.add_menu_entry("Image Plates Off", Plates_Off)

    matSwap = unreal.ToolMenuEntry(
        name="Shader Swap",
        type=unreal.MultiBlockType.MENU_ENTRY,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )

    matSwap.set_label("Shader Swap")
    matSwap.set_tool_tip("Instantly swap two given shaders from your model and automatically rename/reapply to material index")
    matSwap.set_string_command(type=unreal.ToolMenuStringCommandType.PYTHON, custom_type="Shader Swap",
                                  string=("import f_UnrealMaterialSwap; f_UnrealMaterialSwap.runMe()"))

    pipeMenu.add_menu_entry("Shader Swap", matSwap)



    menus.refresh_all_widgets()

    return

def runMe():
    f_createPipelineMenu()
    return