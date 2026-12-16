"""Check saved-target restoration against disposable user project/profile copies."""
import argparse,hashlib,json,os,shutil,subprocess,zipfile
from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET
from orca_build_paths import NATIVE_APP, ORCA_BUILDS
from test_native_plates import write_config

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    parser.add_argument('--project',type=Path,required=True)
    parser.add_argument('--profile-data',type=Path,required=True)
    args=parser.parse_args()
    output=ORCA_BUILDS/'orca-kinship-target-restore'/datetime.now().strftime('%Y%m%d-%H%M%S')
    output.mkdir(parents=True);shutil.copyfile(args.project,output/'input.3mf')
    before=hashlib.sha256(args.project.read_bytes()).hexdigest()
    for folder in ['user','system']:shutil.copytree(args.profile_data/folder,output/'data'/folder)
    text=(args.profile_data/'OrcaSlicer.conf').read_text(encoding='utf-8');actual=json.loads(text[:text.rfind('}')+1])
    machines=actual['local_machines']
    # Every test connection points at loopback; credentials stay out of the fixture.
    endpoints={key:'http://127.0.0.1:9/device-'+str(i) for i,key in enumerate(machines)}
    for key,machine in machines.items():machine['dev_ip']=endpoints[key];machine['access_code']='test-code';machine.pop('ca_file',None)
    u1_profile=None
    for path in (output/'data/user').rglob('*.json'):
        data=json.loads(path.read_text(encoding='utf-8'));host=data.get('print_host','').replace('http://','').replace('https://','').rstrip('/')
        if host in endpoints:data['print_host']=endpoints[host];data['print_host_webui']=endpoints[host]
        for key in ['printhost_apikey','printhost_password','printhost_user','printhost_cafile']:
            if key in data:data[key]=''
        if 'Snapmaker U1' in data.get('name','') and '/machine/' in path.as_posix():u1_profile=data['name']
        path.write_text(json.dumps(data,indent=2),encoding='utf-8')
    write_config(output/'data/OrcaSlicer.conf')
    text=(output/'data/OrcaSlicer.conf').read_text();config=json.loads(text[:text.rfind('}')+1]);config['local_machines']=machines
    text=json.dumps(config,indent='\t');(output/'data/OrcaSlicer.conf').write_text(text+'\n# MD5 checksum '+hashlib.md5(text.encode()).hexdigest().upper()+'\n',encoding='utf-8')
    with zipfile.ZipFile(args.project) as z:
        plates=ET.fromstring(z.read('Metadata/model_settings.config')).findall('plate')
        first=next(json.loads(m.get('value')) for m in plates[0].findall('metadata') if m.get('key')=='orca_pod_printer_context')
    assert first['settings']['printer_model']=='Thinker X400' and first['target']['agent_id']=='moonraker' and u1_profile
    print('Target restoration artifacts: '+str(output),flush=True)
    summary={'status':'running','directory':str(output),'roles':{}}
    try:
        for role in ['write','restart']:
            (output/'scenario.json').write_text(json.dumps({'role':role,'device_id':first['target']['device_id'],'u1_profile':u1_profile}),encoding='utf-8')
            env=dict(os.environ,ORCA_POD_TEST_DIR=str(output),ORCA_POD_TEST_MODE='target-restore')
            with (output/(role+'-process.log')).open('wb') as log:
                result=subprocess.run([str(args.exe),'--datadir',str(output/'data')],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
            report=json.loads((output/'target-restore-report.json').read_text());(output/(role+'-report.json')).write_text(json.dumps(report,indent=2));summary['roles'][role]=report
            assert result.returncode==0 and report['status']=='passed',report.get('error',role)
            print(role+': '+str(len(report['checks']))+' checks passed',flush=True)
        assert hashlib.sha256(args.project.read_bytes()).hexdigest()==before
        summary.update(status='passed',source_project_unchanged=True,real_printer_mutations=0)
    except Exception as error:summary.update(status='failed',error=str(error))
    (output/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='roles'},indent=2))
    return 0 if summary['status']=='passed' else 1

if __name__=='__main__':raise SystemExit(main())
