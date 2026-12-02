import bpy

act = bpy.data.actions.new("Idle")
slot = act.slots.new(id_type='OBJECT', name='ArmatureSlot')
print("Created slot:", slot.name)
