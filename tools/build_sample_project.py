"""Use Orca's own 3MF writer, then duplicate its cube onto a second plate."""
from pathlib import Path
import copy
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from orca_kinship.core import CORE_NS, read_json
ET.register_namespace('', CORE_NS)
ET.register_namespace('p','http://schemas.microsoft.com/3dmanufacturing/production/2015/06')
ET.register_namespace('BambuStudio','http://schemas.bambulab.com/package/2021')

ROOT=Path(__file__).resolve().parents[1]

def main():
    work=ROOT/'work/native-demo'
    work.mkdir(parents=True,exist_ok=True)
    vertices=[(0,0,0),(12,0,0),(12,12,0),(0,12,0),(0,0,12),(12,0,12),(12,12,12),(0,12,12)]
    faces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    stl='solid pod\n'
    for face in faces:
        stl+='facet normal 0 0 0\nouter loop\n'+''.join('vertex %s %s %s\n'%vertices[i] for i in face)+'endloop\nendfacet\n'
    stl+='endsolid pod\n'
    (work/'cube.stl').write_text(stl)
    profiles=ROOT/'examples/profiles'
    args=['C:/Program Files/OrcaSlicer/orca-slicer.exe','--datadir',str(work/'orca-data'),'--load-settings',str(profiles/'Thinker X400 0.4 nozzle.json')+';'+str(profiles/'0.20mm Standard @Thinker X400.json'),'--load-filaments',str(profiles/'Generic PLA @System.json'),'--outputdir',str(work),'--export-3mf','base.3mf','--arrange','1',str(work/'cube.stl')]
    (work/'orca-data').mkdir(exist_ok=True)
    with (work/'export.log').open('wb') as log:
        p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=90)
    if p.returncode or not (work/'base.3mf').exists():
        raise RuntimeError(f'Native export failed {p.returncode}; see {work}')
    with zipfile.ZipFile(work/'base.3mf') as z:
        files={n:z.read(n) for n in z.namelist()}
    ns={'c':CORE_NS}
    root=ET.fromstring(files['3D/3dmodel.model'])
    resources=root.find('c:resources',ns)
    build=root.find('c:build',ns)
    original=build.find('c:item',ns)
    original_id=original.get('objectid')
    new_id=str(max(int(o.get('id')) for o in resources.findall('c:object',ns))+1)
    wrapper=next(o for o in resources.findall('c:object',ns) if o.get('id')==original_id)
    duplicate=copy.deepcopy(wrapper)
    duplicate.set('id',new_id)
    resources.append(duplicate)
    item=copy.deepcopy(original)
    item.set('objectid',new_id)
    transform=item.get('transform').split()
    transform[9]=str(float(transform[9])+480)
    # Same known cube geometry, independently scaled for easy plate identity checks.
    for i in [0,4,8]:transform[i]=str(float(transform[i])*4/3)
    item.set('transform',' '.join(transform))
    build.append(item)
    settings=ET.fromstring(files['Metadata/model_settings.config'])
    objset=next(o for o in settings.findall('object') if o.get('id')==original_id)
    for m in objset.findall('metadata'):
        if m.get('key')=='name':m.set('value','Pod cube 12 mm')
    objset2=copy.deepcopy(objset)
    objset2.set('id',new_id)
    for m in objset2.findall('metadata'):
        if m.get('key')=='name':m.set('value','Pod cube 16 mm')
    settings.append(objset2)
    plate=settings.find('plate')
    plate2=copy.deepcopy(plate)
    for p,ident in [(plate,1),(plate2,2)]:
        for m in p.findall('metadata'):
            if m.get('key')=='plater_id':m.set('value',str(ident))
            if m.get('key')=='plater_name':m.set('value',f'Pod test {ident}')
        if ident==2:
            for m in p.findall('model_instance/metadata'):
                if m.get('key')=='object_id':m.set('value',new_id)
                if m.get('key')=='identify_id':m.set('value','2')
    settings.append(plate2)
    files['3D/3dmodel.model']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    files['Metadata/model_settings.config']=ET.tostring(settings,encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(ROOT/'examples/two-plates.3mf','w',zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items():z.writestr(n,b)
    print('Generated native two-plate demo')

if __name__=='__main__':main()
