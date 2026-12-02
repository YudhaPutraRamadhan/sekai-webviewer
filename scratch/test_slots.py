import bpy

act = bpy.data.actions.new("Idle")
print("Action attributes:", [a for a in dir(act) if not a.startswith('_')])
if hasattr(act, 'slots'):
    print("Action slots:", len(act.slots))
