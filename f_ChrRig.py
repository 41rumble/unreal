import unreal
import json

##TODO: Turn off auto compile - get rid off custom Group and DeformationsSystems logic

## Globals
productionArea = "E:"
artistName = ""

# Manage all variables via show.json
showJson = productionArea + '/show.json'
with open(showJson, 'r') as f:
    showData = f.read()
showVars = json.loads(showData)

# Read in the bone positions
projPath = unreal.Paths.project_dir()
chunks = projPath.split('/')
if len(chunks) > 8 and chunks[7] == 'unreal':  # If we are in the standard unreal asset project path
    type = chunks[4]
    category = chunks[5]
    assetName = chunks[6]

#publishPath = productionArea + '/' + showVars['showName'] + '/pub/assets' + '/' + type + '/' + category + '/' + assetName

# Load the show types and categories from SG cache:
#typesJsonPath = publishPath + '/rig/008/' + assetName + '.json'


def processBones(bonesDict):
    joints = bonesDict.keys()
    # Go through each bone and calculate the offset
    # We rely on the fact that in maya, the bones list is dumped out parent first so all the parent's offsets are caculated first
    for jnt in joints:
        print(bonesDict[jnt]['parent'])
        if bonesDict[jnt]['parent'] == None or bonesDict[jnt]['parent'][0] == 'DeformationSystem':
            bonesDict[jnt]['offset'] = [bonesDict[jnt]['position'][0], bonesDict[jnt]['position'][2],
                                        bonesDict[jnt]['position'][1]]
        else:
            parent = bonesDict[jnt]['parent'][0]
            bonesDict[jnt]['offset'] = [bonesDict[jnt]['position'][0] - bonesDict[parent]['position'][0],
                                        bonesDict[jnt]['position'][2] - bonesDict[parent]['position'][2],
                                        bonesDict[jnt]['position'][1] - bonesDict[parent]['position'][1]]

    return bonesDict


def addNullControl(ctrlName, ctrlOffset, ctrlParent, hierarchy, hierarchy_controller):
    limit_false = unreal.RigControlLimitEnabled(False, False)
    three_zeros = [0.0, 0.0, 0.0]
    three_ones = [1.0, 1.0, 1.0]
    control_settings = unreal.RigControlSettings()
    control_settings.control_type = unreal.RigControlType.EULER_TRANSFORM
    #control_settings.animatable = True
    control_settings.display_name = ctrlName
    control_settings.draw_limits = True
    control_settings.shape_color = unreal.LinearColor(0.0, 0.0, 0.0, 1.0)
    #control_settings.shape_enabled = False
    control_settings.shape_name = ctrlName
    control_settings.shape_visible = True
    control_settings.is_transient_control = False
    control_settings.limit_enabled = [limit_false, limit_false, limit_false, limit_false, limit_false, limit_false,
                                      limit_false, limit_false, limit_false]
    control_settings.primary_axis = unreal.RigControlAxis.X

    parent = unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlParent)
    hierarchy_controller.add_control(ctrlName, parent, control_settings,
                                     unreal.RigHierarchy.make_control_value_from_euler_transform(
                                         unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                               scale=three_ones)))
    hierarchy.set_control_shape_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                          unreal.Transform(location=three_zeros, rotation=three_zeros,
                                                           scale=three_ones), True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MINIMUM)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MAXIMUM)
    hierarchy.set_control_offset_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                           unreal.Transform(location=ctrlOffset, rotation=three_zeros,
                                                            scale=three_ones), True, True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.CURRENT)


def createStandardNulls(jnt, prev_jnt, bonesDict, hierarchy, hierarchy_controller, rig, xPos, yPos, prev_forward,
                        prev_backward):
    global nullOffsets
    global fkControls
    global fkParentingExceptions
    global nullParentOverrides

    # fkJoints = list(fkControls.keys())
    # ikJoints = list(ikControls.keys())

    # We create a null parented to the null/control above it, potentially with an offset
    null_name = jnt + '_null'
    if jnt in list(bonesDict.keys()):
        if bonesDict[jnt]['parent'] != None:
            parent_name = bonesDict[jnt]['parent'][0]
            position = bonesDict[jnt]['offset']
        else:
            parent_name = prev_jnt
            position = [0, 0, 0]
    else:
        parent_name = prev_jnt
        position = [0, 0, 0]

    if jnt in nullOffsets:
        position = [position[0] + nullOffsets[jnt][0], position[1] + nullOffsets[jnt][1],
                    position[2] + nullOffsets[jnt][2]]
    elif parent_name in nullOffsets:
        position = [position[0] - nullOffsets[parent_name][0], position[1] - nullOffsets[parent_name][1],
                    position[2] - nullOffsets[parent_name][2]]
    # if jnt == 'Root_M':
    #    position = [bonesDict[jnt]['position'][0], bonesDict[jnt]['position'][2], bonesDict[jnt]['position'][1]]

    # if parent_name == 'Root_M': # If there is an offset to the Root_M_ctrl node, this will offset all the null children back
    #    position = [bonesDict[jnt]['position'][0], bonesDict[jnt]['position'][2], bonesDict[jnt]['position'][1]]

    parent_null = parent_name + '_null'
    addNullControl(null_name, position, parent_null, hierarchy, hierarchy_controller)

    # Then we create a forward constraint node and link it to the execution chain

    fContraintName = jnt + '_null_fPConstraint'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos),
                                                                  fContraintName)
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Child', '(Type=Bone,Name="' + jnt + '")')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.bMaintainOffset', 'true')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Parents',
                                                         '((Item=(Type=Control,Name="' + null_name + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Weight', '1.0')
    rig.get_controller_by_name('').add_link(prev_forward + '.ExecuteContext', fContraintName + '.ExecuteContext')

    # Then we create a backwards constraint node and link it to the backwards execution chain
    bContraintName = jnt + '_null_bPConstraint'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos + 10000),
                                                                  bContraintName)
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Child',
                                                         '(Type=Control,Name="' + null_name + '")')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.bMaintainOffset', 'true')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Parents',
                                                         '((Item=(Type=Bone,Name="' + jnt + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Weight', '1.0')
    rig.get_controller_by_name('').add_link(prev_backward + '.ExecuteContext', bContraintName + '.ExecuteContext')

    return


def addControlFK(ctrlName, ctrlType, ctrlColor, ctrlSize, ctrlOffsetTrans, ctrlOffsetRot, ctrlParent, parentType,
                 hierarchy, hierarchy_controller, xPos, yPos, rig, jointTarget, prevNodeForward, prevNodeBackward):
    # First the control
    limit_false = unreal.RigControlLimitEnabled(False, False)
    three_zeros = [0.0, 0.0, 0.0]
    three_ones = [1.0, 1.0, 1.0]
    control_settings = unreal.RigControlSettings()
    control_settings.control_type = unreal.RigControlType.EULER_TRANSFORM
    #control_settings.animatable = True
    control_settings.display_name = ctrlName
    control_settings.draw_limits = True
    control_settings.shape_color = unreal.LinearColor(ctrlColor[0], ctrlColor[1], ctrlColor[2], ctrlColor[3])
    #control_settings.shape_enabled = True
    control_settings.shape_name = ctrlType
    control_settings.shape_visible = True
    control_settings.is_transient_control = False
    control_settings.limit_enabled = [limit_false, limit_false, limit_false, limit_false, limit_false, limit_false,
                                      limit_false, limit_false, limit_false]
    control_settings.primary_axis = unreal.RigControlAxis.X
    if ctrlParent == '':
        parent = ''
    else:
        parent = unreal.RigElementKey(type=parentType, name=ctrlParent)
    hierarchy_controller.add_control(ctrlName, parent, control_settings,
                                     unreal.RigHierarchy.make_control_value_from_euler_transform(
                                         unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                               scale=three_ones)))
    hierarchy.set_control_shape_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                          unreal.Transform(location=three_zeros, rotation=ctrlOffsetRot,
                                                           scale=ctrlSize), True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MINIMUM)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MAXIMUM)
    hierarchy.set_control_offset_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                           unreal.Transform(location=ctrlOffsetTrans, rotation=three_zeros,
                                                            scale=three_ones), True, True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.CURRENT)

    # Then add the forward and backwards constraints and link to previous nodes
    # Forwards
    fContraintName = ctrlName + '_fPConstraint'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos),
                                                                  fContraintName)
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Child',
                                                         '(Type=Control,Name="' + jointTarget + '_null")')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.bMaintainOffset', 'true')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Parents',
                                                         '((Item=(Type=CONTROL,Name="' + ctrlName + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(fContraintName + '.Weight', '1.0')

    rig.get_controller_by_name('').add_link(prevNodeForward + '.ExecuteContext',
                                            fContraintName + '.ExecuteContext')

    # Backwards
    bContraintName = ctrlName + '_bPConstraint'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos + 10000),
                                                                  bContraintName)
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Child',
                                                         '(Type=CONTROL,Name="' + ctrlName + '")')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.bMaintainOffset', 'true')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Parents',
                                                         '((Item=(Type=Control,Name="' + jointTarget + '_null"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Weight', '1.0')
    if (prevNodeBackward != None):
        rig.get_controller_by_name('').add_link(prevNodeBackward + '.ExecuteContext',
                                                bContraintName + '.ExecuteContext')

    return


def addControlIK(ctrlName, ctrlType, ctrlColor, ctrlSize, ctrlOffsetTrans, ctrlOffsetRot, ctrlFlip, ctrlParent,
                 hierarchy, hierarchy_controller, xPos, yPos, rig, jointTarget, poleTarget, sourceTarget,
                 prevNodeForward, prevNodeBackward, bonesDict):
    # First the pole control
    poleOffset = [
        bonesDict[poleTarget]['position'][0] + nullOffsets[poleTarget][0] - bonesDict[ctrlParent]['position'][0],
        bonesDict[poleTarget]['position'][2] + nullOffsets[poleTarget][1] - bonesDict[ctrlParent]['position'][2],
        bonesDict[poleTarget]['position'][1] + nullOffsets[poleTarget][2] - bonesDict[ctrlParent]['position'][1],
        ]
    hierarchy_controller.add_null(poleTarget + '_ctrl_null',
                                  unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlParent + '_ctrl'),
                                  unreal.Transform(location=poleOffset, rotation=[0.0, 0.0, 0.0],
                                                   scale=[1.0, 1.0, 1.0]),
                                  False)

    limit_false = unreal.RigControlLimitEnabled(False, False)
    three_zeros = [0.0, 0.0, 0.0]
    three_ones = [1.0, 1.0, 1.0]
    control_settings = unreal.RigControlSettings()
    control_settings.control_type = unreal.RigControlType.EULER_TRANSFORM
    #control_settings.animatable = True
    control_settings.display_name = poleTarget + '_ctrl'
    control_settings.draw_limits = True
    control_settings.shape_color = unreal.LinearColor(ctrlColor[0], ctrlColor[1], ctrlColor[2], ctrlColor[3])
    #control_settings.shape_enabled = True
    control_settings.shape_name = 'Pyramid_Solid'
    control_settings.shape_visible = True
    control_settings.is_transient_control = False
    control_settings.limit_enabled = [limit_false, limit_false, limit_false, limit_false, limit_false, limit_false,
                                      limit_false, limit_false, limit_false]
    control_settings.primary_axis = unreal.RigControlAxis.X

    parent = unreal.RigElementKey(type=unreal.RigElementType.NULL, name=poleTarget + '_ctrl_null')
    hierarchy_controller.add_control(poleTarget + '_ctrl', parent, control_settings,
                                     unreal.RigHierarchy.make_control_value_from_euler_transform(
                                         unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                               scale=three_ones)))
    hierarchy.set_control_shape_transform(
        unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=poleTarget + '_ctrl'),
        unreal.Transform(location=three_zeros, rotation=ctrlOffsetRot, scale=ctrlSize), True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=poleTarget + '_ctrl'),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MINIMUM)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=poleTarget + '_ctrl'),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MAXIMUM)
    hierarchy.set_control_offset_transform(
        unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=poleTarget + '_ctrl'),
        unreal.Transform(location=three_zeros, rotation=three_zeros, scale=three_ones), True, True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=poleTarget + '_ctrl'),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.CURRENT)

    # Then the effector
    ctrlOffset = [bonesDict[jointTarget]['position'][0] - bonesDict[sourceTarget]['position'][0] + ctrlOffsetTrans[0],
                  bonesDict[jointTarget]['position'][2] - bonesDict[sourceTarget]['position'][2] + ctrlOffsetTrans[1],
                  bonesDict[jointTarget]['position'][1] - bonesDict[sourceTarget]['position'][1] + ctrlOffsetTrans[2]]

    limit_false = unreal.RigControlLimitEnabled(False, False)
    three_zeros = [0.0, 0.0, 0.0]
    three_ones = [1.0, 1.0, 1.0]
    control_settings = unreal.RigControlSettings()
    control_settings.control_type = unreal.RigControlType.EULER_TRANSFORM
    #control_settings.animatable = True
    control_settings.display_name = ctrlName
    control_settings.draw_limits = True
    control_settings.shape_color = unreal.LinearColor(ctrlColor[0], ctrlColor[1], ctrlColor[2], ctrlColor[3])
    #control_settings.shape_enabled = True
    control_settings.shape_name = ctrlType
    control_settings.shape_visible = True
    control_settings.is_transient_control = False
    control_settings.limit_enabled = [limit_false, limit_false, limit_false, limit_false, limit_false, limit_false,
                                      limit_false, limit_false, limit_false]
    control_settings.primary_axis = unreal.RigControlAxis.X

    parent = unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlParent + '_ctrl')
    hierarchy_controller.add_control(ctrlName, parent, control_settings,
                                     unreal.RigHierarchy.make_control_value_from_euler_transform(
                                         unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                               scale=three_ones)))
    hierarchy.set_control_shape_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                          unreal.Transform(location=three_zeros, rotation=ctrlOffsetRot,
                                                           scale=ctrlSize), True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MINIMUM)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MAXIMUM)
    hierarchy.set_control_offset_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                           unreal.Transform(location=ctrlOffset, rotation=three_zeros,
                                                            scale=three_ones), True, True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.CURRENT)

    # Now we setup the constraints and rigging logic

    # Forward
    IK_name = jointTarget + '_IK'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_TwoBoneIKSimplePerItem',
                                                                  'Execute', unreal.Vector2D(xPos + 400, yPos - 200),
                                                                  IK_name)
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.ItemA', '(Type=Bone,Name="' + sourceTarget + '")')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.ItemB', '(Type=Bone,Name="' + poleTarget + '")')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.EffectorItem',
                                                         '(Type=Bone,Name="' + jointTarget + '")')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.Effector',
                                                         '(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))')
    if ctrlFlip:
        rig.get_controller_by_name('').set_pin_default_value(IK_name + '.PrimaryAxis',
                                                             '(X=1.000000,Y=0.000000,Z=0.000000)')
        rig.get_controller_by_name('').set_pin_default_value(IK_name + '.SecondaryAxis',
                                                             '(X=0.000000,Y=0.900000,Z=0.000000)')
    else:
        rig.get_controller_by_name('').set_pin_default_value(IK_name + '.PrimaryAxis',
                                                             '(X=-1.000000,Y=0.000000,Z=0.000000)')
        rig.get_controller_by_name('').set_pin_default_value(IK_name + '.SecondaryAxis',
                                                             '(X=0.000000,Y=-0.900000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.SecondaryAxisWeight', '0.0')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.PoleVector', '(X=0.000000,Y=0.000000,Z=1.000000)')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.PoleVectorKind', 'Direction')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.PoleVectorSpace', '(Type=Bone,Name="")')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.bEnableStretch', 'false')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.StretchStartRatio', '0.750000')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.StretchMaximumRatio', '1.250000')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.Weight', '1.000000')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.bPropagateToChildren', 'True')
    rig.get_controller_by_name('').set_pin_default_value(IK_name + '.DebugSettings',
                                                         '(Scale=10.000000,WorldOffset=(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000)))')

    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos - 200),
                                                                  jointTarget + '_fPConstraint')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.Child',
                                                         '(Type=Bone,Name=' + jointTarget + ')')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.bMaintainOffset', 'True')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.Parents',
                                                         '((Item=(Type=Control,Name="' + jointTarget + '_ctrl"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_fPConstraint.Weight', '1.000000')

    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_GetTransform', 'Execute',
                                                                  unreal.Vector2D(xPos, yPos + 100),
                                                                  jointTarget + '_GetTransform')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_GetTransform.Item',
                                                         '(Type=Bone,Name="' + jointTarget + '")')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_GetTransform.Space', 'GlobalSpace')

    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_GetTransform', 'Execute',
                                                                  unreal.Vector2D(xPos, yPos + 200),
                                                                  poleTarget + '_GetTransform')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_GetTransform.Item',
                                                         '(Type=Control,Name="' + poleTarget + '_ctrl")')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_GetTransform.Space', 'GlobalSpace')

    rig.get_controller_by_name('').add_unit_node_from_struct_path(
        '/Script/ControlRig.RigUnit_PositionConstraintLocalSpaceOffset', 'Execute',
        unreal.Vector2D(xPos + 800, yPos), poleTarget + '_ctrl_null_fPosConstraint')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_null_fPosConstraint.Child',
                                                         '(Type=Null,Name="' + poleTarget + '_ctrl_null")')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_null_fPosConstraint.bMaintainOffset',
                                                         'true')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_null_fPosConstraint.Filter',
                                                         '(bX=True,bY=True,bZ=True)')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_null_fPosConstraint.Parents',
                                                         '((Item=(Type=Bone,Name="' + poleTarget + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_null_fPosConstraint.Weight', '1.000000')

    # Backwards constraints - One for the pole, another for the effector
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos, yPos + 10000),
                                                                  jointTarget + '_ctrl_bPConstraint')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.Child',
                                                         '(Type=Control,Name=' + jointTarget + '_ctrl)')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.bMaintainOffset', 'True')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.Parents',
                                                         '((Item=(Type=Bone,Name="' + jointTarget + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(jointTarget + '_ctrl_bPConstraint.Weight', '1.000000')

    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos+300, yPos + 10000),
                                                                  poleTarget + '_ctrl_bPConstraint')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.Child',
                                                         '(Type=Control,Name=' + poleTarget + '_ctrl)')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.bMaintainOffset',
                                                         'True')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.Parents',
                                                         '((Item=(Type=Bone,Name="' + poleTarget + '"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(poleTarget + '_ctrl_bPConstraint.Weight', '1.000000')

    # Now link up the nodes

    rig.get_controller_by_name('').add_link(jointTarget + '_GetTransform.Transform', IK_name + '.Effector')
    rig.get_controller_by_name('').add_link(poleTarget + '_GetTransform.Transform.Translation', IK_name + '.PoleVector')

    # Finally link up the execution order

    rig.get_controller_by_name('').add_link(prevNodeForward + '.ExecuteContext',
                                            jointTarget + '_fPConstraint.ExecuteContext')
    rig.get_controller_by_name('').add_link(jointTarget + '_fPConstraint.ExecuteContext', IK_name + '.ExecuteContext')
    rig.get_controller_by_name('').add_link(IK_name + '.ExecuteContext',
                                            poleTarget + '_ctrl_null_fPosConstraint.ExecuteContext')

    rig.get_controller_by_name('').add_link(prevNodeBackward + '.ExecuteContext',
                                            poleTarget + '_ctrl_bPConstraint.ExecuteContext')
    rig.get_controller_by_name('').add_link(poleTarget + '_ctrl_bPConstraint.ExecuteContext',
                                            jointTarget + '_ctrl_bPConstraint.ExecuteContext')

    return


def addControlLookat(ctrlName, ctrlType, ctrlColor, ctrlSize, ctrlOffsetTrans, ctrlOffsetRot, ctrlParent, parentType,
                     hierarchy, hierarchy_controller, xPos, yPos, rig, jointTarget, prevNodeForward, prevNodeBackward,
                     bonesDict):
    limit_false = unreal.RigControlLimitEnabled(False, False)
    three_zeros = [0.0, 0.0, 0.0]
    three_ones = [1.0, 1.0, 1.0]

    # First the control
    otherJoint = lookAtControls[jointTarget]['otherJoint']
    eyeLookAtPos = [(bonesDict[jointTarget]['position'][0] + bonesDict[otherJoint]['position'][0]) * 0.5,
                    (bonesDict[jointTarget]['position'][2] + bonesDict[otherJoint]['position'][2]) * 0.5,
                    (bonesDict[jointTarget]['position'][1] + bonesDict[otherJoint]['position'][1]) * 0.5]
    headPos = [bonesDict[ctrlParent]['position'][0], bonesDict[ctrlParent]['position'][2],
               bonesDict[ctrlParent]['position'][1]]

    offsetPos = [eyeLookAtPos[0] - headPos[0] + nullOffsets[jointTarget][0] + ctrlOffsetTrans[0],
                 eyeLookAtPos[1] - headPos[1] + nullOffsets[jointTarget][1] + ctrlOffsetTrans[1],
                 eyeLookAtPos[2] - headPos[2] + nullOffsets[jointTarget][2] + ctrlOffsetTrans[2]]
    control_settings = unreal.RigControlSettings()
    control_settings.control_type = unreal.RigControlType.EULER_TRANSFORM
    #control_settings.animatable = True
    control_settings.display_name = ctrlName
    control_settings.draw_limits = True
    control_settings.shape_color = unreal.LinearColor(ctrlColor[0], ctrlColor[1], ctrlColor[2], ctrlColor[3])
    #control_settings.shape_enabled = True
    control_settings.shape_name = ctrlType
    control_settings.shape_visible = True
    control_settings.is_transient_control = False
    control_settings.limit_enabled = [limit_false, limit_false, limit_false, limit_false, limit_false, limit_false,
                                      limit_false, limit_false, limit_false]
    control_settings.primary_axis = unreal.RigControlAxis.X
    if ctrlParent == '':
        parent = ''
    else:
        parent = unreal.RigElementKey(type=parentType, name=ctrlParent + '_ctrl')
    hierarchy_controller.add_control(ctrlName, parent, control_settings,
                                     unreal.RigHierarchy.make_control_value_from_euler_transform(
                                         unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                               scale=three_ones)))
    hierarchy.set_control_shape_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                          unreal.Transform(location=three_zeros, rotation=ctrlOffsetRot,
                                                           scale=ctrlSize), True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MINIMUM)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.MAXIMUM)
    hierarchy.set_control_offset_transform(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                           unreal.Transform(location=offsetPos, rotation=three_zeros,
                                                            scale=three_ones), True, True)
    hierarchy.set_control_value(unreal.RigElementKey(type=unreal.RigElementType.CONTROL, name=ctrlName),
                                unreal.RigHierarchy.make_control_value_from_euler_transform(
                                    unreal.EulerTransform(location=three_zeros, rotation=three_zeros,
                                                          scale=three_ones)),
                                unreal.RigControlValueType.CURRENT)

    # Then the constraints

    # Forwards
    function_rig = unreal.load_object(
        name='/ControlRig/StandardFunctionLibrary/StandardFunctionLibrary.StandardFunctionLibrary', outer=None)
    rig.get_controller_by_name('').add_function_reference_node(
        function_rig.get_local_function_library().find_function('AimAt'), unreal.Vector2D(xPos, yPos - 400),
        'LAimAt')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.object', '(Type=Bone,Name="' + jointTarget + '")')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.target', '(Type=Control,Name="' + ctrlName + '")')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.Up Vector Object', '(Name="")')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.Axis', '(X=1.000000,Y=0.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.Up Vector Axis', '(X=0.000000,Y=-1.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('LAimAt.Active', 'true')
    function_rig = unreal.load_object(
        name='/ControlRig/StandardFunctionLibrary/StandardFunctionLibrary.StandardFunctionLibrary', outer=None)
    rig.get_controller_by_name('').add_function_reference_node(
        function_rig.get_local_function_library().find_function('AimAt'), unreal.Vector2D(xPos, yPos + 400),
        'RAimAt')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.object', '(Type=Bone,Name="' + otherJoint + '")')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.target', '(Type=Control,Name="' + ctrlName + '")')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.Up Vector Object', '(Name="")')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.Axis', '(X=10.000000,Y=0.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.Up Vector Axis',
                                                         '(X=0.000000,Y=-1.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('RAimAt.Active', 'true')

    # Backwards
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_GetTransform', 'Execute',
                                                                  unreal.Vector2D(xPos, yPos + 9700),
                                                                  'GetTransformL')
    rig.get_controller_by_name('').set_pin_default_value('GetTransformL.Item',
                                                         '(Type=Control,Name="' + jointTarget + '_null")')
    rig.get_controller_by_name('').set_pin_default_value('GetTransformL.Space', 'GlobalSpace')
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_GetTransform', 'Execute',
                                                                  unreal.Vector2D(xPos, yPos + 10300),
                                                                  'GetTransformR')
    rig.get_controller_by_name('').set_pin_default_value('GetTransformR.Item',
                                                         '(Type=Control,Name="' + otherJoint + '_null")')
    rig.get_controller_by_name('').set_pin_default_value('GetTransformR.Space', 'GlobalSpace')
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_MathVectorAdd', 'Execute',
                                                                  unreal.Vector2D(xPos + 300, yPos + 10000),
                                                                  'MathVectorAdd')
    rig.get_controller_by_name('').set_pin_default_value('MathVectorAdd.A', '(X=0.000000,Y=0.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('MathVectorAdd.B', '(X=0.000000,Y=0.000000,Z=0.000000)')
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_MathVectorScale',
                                                                  'Execute', unreal.Vector2D(xPos + 600, yPos + 10000),
                                                                  'MathVectorScale')
    rig.get_controller_by_name('').set_pin_default_value('MathVectorScale.Value', '(X=0.000000,Y=0.000000,Z=0.000000)')
    rig.get_controller_by_name('').set_pin_default_value('MathVectorScale.Factor', '0.500000')

    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_SetTransform', 'Execute',
                                                                  unreal.Vector2D(xPos + 900, yPos + 10000),
                                                                  ctrlName + '_SetTransform')
    rig.get_controller_by_name('').set_pin_default_value(ctrlName + '_SetTransform.Item',
                                                         '(Type=Control,Name="' + ctrlName + '")')
    rig.get_controller_by_name('').set_pin_default_value(ctrlName + '_SetTransform.Space', 'GlobalSpace')
    rig.get_controller_by_name('').set_pin_default_value(ctrlName + '_SetTransform.Transform',
                                                         '(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(ctrlName + '_SetTransform.Weight', '1.000000')
    rig.get_controller_by_name('').set_pin_default_value(ctrlName + '_SetTransform.bPropagateToChildren', 'True')

    bContraintName = ctrlName + '_bPConstraint'
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_ParentConstraint',
                                                                  'Execute', unreal.Vector2D(xPos + 1200, yPos + 10000),
                                                                  bContraintName)
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Child',
                                                         '(Type=CONTROL,Name="' + ctrlName + '")')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.bMaintainOffset', 'true')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Filter',
                                                         '(TranslationFilter=(bX=True,bY=True,bZ=True),RotationFilter=(bX=True,bY=True,bZ=True),ScaleFilter=(bX=True,bY=True,bZ=True))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Parents',
                                                         '((Item=(Type=Control,Name="' + ctrlParent + '_null"),Weight=1.000000))')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.AdvancedSettings',
                                                         '(RotationOrderForFilter=XZY)')
    rig.get_controller_by_name('').set_pin_default_value(bContraintName + '.Weight', '1.0')


    # Finally the linkage

    rig.get_controller_by_name('').add_link(prevNodeForward + '.ExecuteContext', 'LAimAt.ExecuteContext')
    rig.get_controller_by_name('').add_link('LAimAt.ExecuteContext', 'RAimAt.ExecuteContext')

    rig.get_controller_by_name('').add_link('GetTransformL.Transform.Translation', 'MathVectorAdd.A')
    rig.get_controller_by_name('').add_link('GetTransformR.Transform.Translation', 'MathVectorAdd.B')
    rig.get_controller_by_name('').add_link('MathVectorAdd.Result', 'MathVectorScale.Value')
    rig.get_controller_by_name('').add_link('MathVectorScale.Result', ctrlName + '_SetTransform.Transform.Translation')


    rig.get_controller_by_name('').add_link(prevNodeBackward + '.ExecuteContext',
                                            ctrlName + '_SetTransform.ExecuteContext')
    rig.get_controller_by_name('').add_link(ctrlName + '_SetTransform.ExecuteContext',
                                            bContraintName + '.ExecuteContext')


    print (ctrlName + '_SetTransform.ExecuteContext')
    print (bContraintName + '.ExecuteContext')
    return


def autoRig(skelMeshPath, boneJson):
    global nullOffsets
    global fkControls
    global ikControls
    global lookAtControls

    with open(boneJson, 'r') as f:
        bonesDict = f.read()

    bonesDict = json.loads(bonesDict)
    joints = bonesDict.keys()
    bonesDict = processBones(bonesDict)  # was mispelled - hmmmmmm

    unreal.load_module('ControlRigDeveloper')
    factory = unreal.ControlRigBlueprintFactory
    #skelMesh = unreal.load_object(name=skelMeshPath, outer=None)
    # rig = factory.create_control_rig_from_skeletal_mesh_or_skeleton(skelMesh)
    rig = unreal.load_object(name=skelMeshPath + '_CtrlRig', outer=None)

    library = rig.get_local_function_library()
    library_controller = rig.get_controller(library)
    hierarchy = rig.hierarchy
    hierarchy_controller = hierarchy.get_controller()

    tokens = boneJson.split('/')
    assetType = tokens[4]

    if assetType == 'chr':
        nullOffsets = {'Elbow_L': [0, -25, 0], 'Elbow_R': [0, -25, 0], 'Knee_L': [0, 25, 0], 'Knee_R': [0, 25, 0],
                       'Eye_L': [0, 40, 0], 'Eye_R': [0, 40, 0]}  # For pole vectors

        fkControls = {
            'Root_M': {'ctrlType': 'Hexagon_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'offsetB',
                       'ctrlSize': [6, 6, 6], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 0]},
            'RootPart1_M': {'ctrlType': 'Triangle_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'Root_M',
                            'ctrlSize': [8, 8, 8], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 180]},
            'Spine1_M': {'ctrlType': 'Triangle_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0],
                         'ctrlParent': 'RootPart1_M',
                         'ctrlSize': [6, 6, 6], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 180]},
            'Neck_M': {'ctrlType': 'Circle_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'Spine1_M',
                       'ctrlSize': [3.5, 3.5, 3.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 0]},
            'Head_M': {'ctrlType': 'Circle_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'Neck_M',
                       'ctrlSize': [3.0, 3.0, 3.0], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 0]},
            'Shoulder_L': {'ctrlType': 'HalfCircle_Thick', 'ctrlColor': [0.0, 0.15, 0.75, 1.0],
                           'ctrlParent': 'Spine1_M',
                           'ctrlSize': [2.5, 2.5, 2.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [-30, 0, 90]},
            'Shoulder_R': {'ctrlType': 'HalfCircle_Thick', 'ctrlColor': [1.0, 0.0, 0.0, 1.0],
                           'ctrlParent': 'Spine1_M',
                           'ctrlSize': [2.5, 2.5, 2.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [30, 0, 90]},
            'Hip_L': {'ctrlType': 'HalfCircle_Thick', 'ctrlColor': [0.0, 0.15, 0.75, 1.0], 'ctrlParent': 'Root_M',
                      'ctrlSize': [2.5, 2.5, 2.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 90, 0]},
            'Hip_R': {'ctrlType': 'HalfCircle_Thick', 'ctrlColor': [1.0, 0.0, 0.0, 1.0], 'ctrlParent': 'Root_M',
                      'ctrlSize': [2.5, 2.5, 2.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, -90, 0]},

            }

        ikControls = {
            'Wrist_L': {'ctrlType': 'Box_Thick', 'ctrlColor': [0.0, 0.15, 0.75, 1.0], 'ctrlParent': 'Shoulder_L',
                        'ctrlSize': [1, 1, 1], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, -90, 0],
                        'pole_jnt': 'Elbow_L', 'source_jnt': 'Shoulder_L', 'flip': False},
            'Wrist_R': {'ctrlType': 'Box_Thick', 'ctrlColor': [1.0, 0.0, 0.0, 1.0], 'ctrlParent': 'Shoulder_R',
                        'ctrlSize': [1, 1, 1], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, -90, 0],
                        'pole_jnt': 'Elbow_R', 'source_jnt': 'Shoulder_R', 'flip': True},
            'Ankle_L': {'ctrlType': 'Box_Thick', 'ctrlColor': [0.0, 0.15, 0.75, 1.0], 'ctrlParent': 'Hip_L',
                        'ctrlSize': [1.5, 1.5, 1.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 90, 0],
                        'pole_jnt': 'Knee_L', 'source_jnt': 'Hip_L', 'flip': False},
            'Ankle_R': {'ctrlType': 'Box_Thick', 'ctrlColor': [1.0, 0.0, 0.0, 1.0], 'ctrlParent': 'Hip_R',
                        'ctrlSize': [1.5, 1.5, 1.5], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 90, 0],
                        'pole_jnt': 'Knee_R', 'source_jnt': 'Hip_R', 'flip': True}
            }

        lookAtControls = {
            'Eye_L': {'ctrlType': 'Arrow4_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'Head_M',
                      'ctrlSize': [2, 2, 2], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 90],
                      'otherJoint': 'Eye_R'}
            }
    else:
        nullOffsets= {}
        fkControls = {
            'Root_M': {'ctrlType': 'Hexagon_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'offsetB',
                       'ctrlSize': [6, 6, 6], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 0]},
            'Body_M': {'ctrlType': 'Circle_Thick', 'ctrlColor': [0.75, 0.3, 0.0, 1.0], 'ctrlParent': 'Root_M',
                       'ctrlSize': [25, 25, 25], 'offsetTrans': [0, 0, 0], 'offsetRot': [0, 0, 0]},
        }
        ikControls = {}
        lookAtControls = {}


    ## Here is where we build the rig
    # Build the first two top level controller nodes manually
    xPos = 0
    yPos = -5000
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_BeginExecution',
                                                                  'Execute', unreal.Vector2D(xPos, yPos),
                                                                  'RigUnit_BeginExecution')
    rig.get_controller_by_name('').add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_InverseExecution',
                                                                  'Execute', unreal.Vector2D(xPos, yPos + 10000),
                                                                  'InverseExecution')

    prev_forward_node = 'RigUnit_BeginExecution'
    prev_backward_node = 'InverseExecution'


    ## FK
    firstBackwardControlNode = 'offsetA_ctrl_bPConstraint'
    fkJoints = list(fkControls.keys())
    xPos += 300
    addControlFK('offsetA_ctrl', 'Circle_Thick', [1.0, 0.0, 0.95, 1.000000], [8.7, 8.7, 8.7], [0.0, 0.0, 0.0],
                 [0.0, 0.0, 0.0],
                 '', None, hierarchy, hierarchy_controller, xPos, yPos, rig,
                 'Root_M', prev_forward_node, None)
    xPos += 300
    addControlFK('offsetB_ctrl', 'Arrow4_Thick', [0.0, 0.5, 0.000000, 1.000000], [7.5, 7.5, 7.5], [0.0, 0.0, 0.0],
                 [0.0, 0.0, 0.0],
                 'offsetA_ctrl', unreal.RigElementType.CONTROL, hierarchy, hierarchy_controller, xPos, yPos, rig,
                 'Root_M', 'offsetA_ctrl_fPConstraint', 'offsetA_ctrl_bPConstraint')

    prev_forward_node = 'offsetB_ctrl_fPConstraint'
    prev_backward_node = 'offsetB_ctrl_bPConstraint'


    for jnt in fkJoints:
        xPos += 300
        parent_name = bonesDict[jnt]['parent'][0]
        # Special case Root_M on each asset, as we want to offset the control from the jnt based on the world position of the joint
        if jnt == 'Root_M':
            ctrlTransOffset = [0, 0, 0]
            ctrlParent = 'offsetB_ctrl'

        elif parent_name == 'Root_M':
            ctrlTransOffset = [
                bonesDict[jnt]['position'][0] + fkControls[jnt]['offsetTrans'][0],
                bonesDict[jnt]['position'][2] + fkControls[jnt]['offsetTrans'][1],
                bonesDict[jnt]['position'][1] + fkControls[jnt]['offsetTrans'][2]]
            ctrlParent = 'Root_M_ctrl'

        else:
            parent_name = fkControls[jnt]['ctrlParent']
            ctrlTransOffset = [
                bonesDict[jnt]['position'][0] - bonesDict[parent_name]['position'][0] + fkControls[jnt]['offsetTrans'][
                    0],
                bonesDict[jnt]['position'][2] - bonesDict[parent_name]['position'][2] + fkControls[jnt]['offsetTrans'][
                    1],
                bonesDict[jnt]['position'][1] - bonesDict[parent_name]['position'][1] + fkControls[jnt]['offsetTrans'][
                    2]]
            ctrlParent = parent_name + '_ctrl'

        addControlFK(jnt + '_ctrl', fkControls[jnt]['ctrlType'], fkControls[jnt]['ctrlColor'],
                     fkControls[jnt]['ctrlSize'], ctrlTransOffset, fkControls[jnt]['offsetRot'], ctrlParent,
                     unreal.RigElementType.CONTROL, hierarchy, hierarchy_controller, xPos, yPos, rig,
                     jnt, prev_forward_node, prev_backward_node)
        prev_forward_node = jnt + '_ctrl_fPConstraint'
        prev_backward_node = jnt + '_ctrl_bPConstraint'

        if xPos > 12000:
            yPos += 1000
            xPos = 0

    lastBackwardFKNode = prev_backward_node

    ## Nulls
    firstBackwardNullNode = 'Group_null_bPConstraint'

    xPos += 300
    createStandardNulls('Group', '', bonesDict, hierarchy, hierarchy_controller, rig, xPos, yPos,
                        prev_forward_node, prev_backward_node)

    xPos += 300
    createStandardNulls('DeformationSystem', 'Group', bonesDict, hierarchy, hierarchy_controller, rig, xPos, yPos,
                        'Group_null_fPConstraint', 'Group_null_bPConstraint')

    prev_forward_node = 'DeformationSystem_null_fPConstraint'
    prev_backward_node = 'DeformationSystem_null_bPConstraint'
    for jnt in joints:
        xPos += 300
        if bonesDict[jnt]['parent'] == None:
            parent_name = 'DeformationSystem'
        else:
            parent_name = bonesDict[jnt]['parent'][0]
        createStandardNulls(jnt, parent_name, bonesDict, hierarchy, hierarchy_controller, rig, xPos, yPos,
                            prev_forward_node,
                            prev_backward_node)
        prev_forward_node = jnt + '_null_fPConstraint'
        prev_backward_node = jnt + '_null_bPConstraint'

        if xPos > 12000:
            yPos += 1000
            xPos = 0

    lastBackwardNUllNode = prev_backward_node

    ## IK - if any

    ikJoints = list(ikControls.keys())
    if len(ikJoints) > 0:
        firstBackwardIKNode = ikControls[ikJoints[0]]['pole_jnt'] + '_ctrl_bPConstraint'

    for jnt in ikJoints:
        xPos += 300
        addControlIK(jnt + '_ctrl', ikControls[jnt]['ctrlType'], ikControls[jnt]['ctrlColor'],
                     ikControls[jnt]['ctrlSize'], ikControls[jnt]['offsetTrans'], ikControls[jnt]['offsetRot'],
                     ikControls[jnt]['flip'], ikControls[jnt]['ctrlParent'], hierarchy, hierarchy_controller, xPos,
                     yPos, rig,
                     jnt, ikControls[jnt]['pole_jnt'], ikControls[jnt]['source_jnt'], prev_forward_node,
                     prev_backward_node, bonesDict)

        prev_forward_node = ikControls[jnt]['pole_jnt'] + '_ctrl_null_fPosConstraint'
        prev_backward_node = jnt + '_ctrl_bPConstraint'
        xPos += 1200

        if xPos > 12000:
            yPos += 1000
            xPos = 0

    ## Look at - if any

    for jnt in list(lookAtControls.keys()):
        xPos += 300
        addControlLookat('lookat_ctrl', lookAtControls[jnt]['ctrlType'], lookAtControls[jnt]['ctrlColor'],
                         lookAtControls[jnt]['ctrlSize'], lookAtControls[jnt]['offsetTrans'],
                         lookAtControls[jnt]['offsetRot'], lookAtControls[jnt]['ctrlParent'],
                         unreal.RigElementType.CONTROL, hierarchy, hierarchy_controller, xPos, yPos, rig,
                         jnt, prev_forward_node, prev_backward_node, bonesDict)
        prev_forward_node = 'RAimAt'
        prev_backward_node = 'lookat_ctrl_bPConstraint'

        if xPos > 12000:
            yPos += 1000
            xPos = 0


    # Reorder the backwards solve so that the nulls go first.

    rig.get_controller_by_name('').add_link('InverseExecution.ExecuteContext', firstBackwardNullNode + '.ExecuteContext')
    rig.get_controller_by_name('').add_link(lastBackwardNUllNode + '.ExecuteContext',
                                            firstBackwardControlNode + '.ExecuteContext')
    if (len(ikJoints) > 0):
        print(lastBackwardFKNode)
        print(firstBackwardIKNode)
        rig.get_controller_by_name('').add_link(lastBackwardFKNode + '.ExecuteContext',
                                                firstBackwardIKNode + '.ExecuteContext')


    ## Done building the rig, clean up, compile, and exit

    del (factory)
    del (library)
    del (library_controller)
    del (hierarchy)
    del (hierarchy_controller)

    rig.recompile_vm()
    # request the control rig to run an init pass (initialize all units)
    rig.request_control_rig_init()
    # request the control rig to run a full rig compile
    unreal.BlueprintEditorLibrary.compile_blueprint(rig)


def createCtrlRig (skelMeshPath):
    unreal.load_module('ControlRigDeveloper')
    factory = unreal.ControlRigBlueprintFactory
    skelMesh = unreal.load_object(name=skelMeshPath, outer=None)
    rig = factory.create_control_rig_from_skeletal_mesh_or_skeleton(skelMesh)
    rig.recompile_vm()
    unreal.BlueprintEditorLibrary.compile_blueprint(rig)

    del(factory)

    return

#autoRig('/Game/peach/assets/vhl/aerial/hangGlider/rig/hangGlider', 'P:/peach/pub/assets/vhl/aerial/hangGlider/rig/001/hangGlider.json')