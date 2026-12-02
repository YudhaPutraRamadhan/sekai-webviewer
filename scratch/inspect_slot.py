import bpy

act = bpy.data.actions.new("Idle")
slot = act.slots.new(name="ArmatureSlot", id_type='OBJECT')
print("Slot dir:", [a for a in dir(slot) if not a.startswith('_')])
for k in dir(slot):
    if not k.startswith('_'):
        print(f"{k} = {getattr(slot, k)}")
