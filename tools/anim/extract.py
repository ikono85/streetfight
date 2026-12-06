import bpy,sys,json,os,math,mathutils
src=sys.argv[sys.argv.index('--')+1];out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith('.fbx'):bpy.ops.import_scene.fbx(filepath=src,automatic_bone_orientation=False)
else:bpy.ops.import_scene.gltf(filepath=src)
arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
arm=max(arms,key=lambda a:len(a.data.bones))
act=arm.animation_data.action if arm.animation_data else None
acts=[a.name for a in bpy.data.actions]
names=[b.name for b in arm.data.bones]
def find(*cands):
    low={n.lower().replace('mixamorig:','').replace('mixamorig_',''):n for n in names}
    for c in cands:
        if c.lower() in low:return low[c.lower()]
    return None
MAP={'hips':find('pelvis','hips'),'sp1':find('spine_01','spine'),'sp3':find('spine_03','spine2'),'neck':find('neck_01','neck'),'head':find('head'),
 'uaL':find('upperarm_l','leftarm'),'laL':find('lowerarm_l','leftforearm'),'hL':find('hand_l','lefthand'),
 'uaR':find('upperarm_r','rightarm'),'laR':find('lowerarm_r','rightforearm'),'hR':find('hand_r','righthand'),
 'tL':find('thigh_l','leftupleg'),'cL':find('calf_l','leftleg'),'fL':find('foot_l','leftfoot'),'bL':find('ball_l','lefttoebase'),
 'tR':find('thigh_r','rightupleg'),'cR':find('calf_r','rightleg'),'fR':find('foot_r','rightfoot'),'bR':find('ball_r','righttoebase')}
sc=bpy.context.scene
if act:f0,f1=[int(round(x)) for x in act.frame_range]
else:f0,f1=sc.frame_start,sc.frame_end
fps=sc.render.fps/sc.render.fps_base
frames=[]
def snap():
    d={}
    for k,n in MAP.items():
        if not n:continue
        pb=arm.pose.bones[n];m=arm.matrix_world@pb.matrix
        h=m.translation;y=(m.to_3x3()@mathutils.Vector((0,1,0))).normalized()
        d[k]=[round(h.x,4),round(h.y,4),round(h.z,4)];d[k+'_y']=[round(y.x,4),round(y.y,4),round(y.z,4)]
    return d
# rest pose
for pb in arm.pose.bones:pb.matrix_basis.identity()
if arm.animation_data:
    sv=arm.animation_data.action;arm.animation_data.action=None;bpy.context.view_layer.update();rest=snap();arm.animation_data.action=sv
else:rest=snap()
for f in range(f0,f1+1):
    sc.frame_set(f);frames.append(snap())
json.dump({'src':os.path.basename(src),'fps':fps,'f0':f0,'f1':f1,'action':act.name if act else None,'actions':acts,'nb':len(names),'bones':names[:8],'map':MAP,'rest':rest,'frames':frames},open(out,'w'))
print('OK',os.path.basename(src),'frames',f1-f0+1,'fps',fps,'bones',len(names),'missing',[k for k,v in MAP.items() if not v])
