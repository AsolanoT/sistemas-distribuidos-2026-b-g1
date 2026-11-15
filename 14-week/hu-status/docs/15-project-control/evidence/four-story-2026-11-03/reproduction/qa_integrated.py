"""Private combined QA verification, distinct from the unchanged full-suite run."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'scripts')]
import full_composition,inf06_sales_persistence,operations as ops,verify_local as local
held={}
def callback(context):
 customers=ROOT.parent/'synkro-customers-portal'
 private=full_composition.private_directory(customers)
 try:
  subprocess.run(['npm','ci'],cwd=customers,check=True,timeout=600)
  for name,env_key,driver in [('fe09','FE09_CONFIG','fe09_reports.mjs'),('auth16','AUTH16_CONFIG','auth16_browser.mjs'),('recovery','QA_RECOVERY_CONFIG','qa_recovery.mjs')]:
   script=private/'infra-acceptance.mjs';script.write_text((ROOT/'tests'/driver).read_text());os.chmod(script,0o600)
   config=context.folder/(name+'-config.json');result=context.folder/(name+'-browser.json')
   config.write_text(json.dumps(dict(origin=context.origin,adminEmail=context.admin_email,adminPassword=context.admin_password,resultPath=str(result))));os.chmod(config,0o600)
   child=subprocess.run([os.environ.get('SYNKRO_NODE','node'),str(script)],cwd=customers,env=dict(os.environ,**{env_key:str(config)}),timeout=1200)
   value=json.loads(result.read_text()) if result.exists() else dict(status='FAILED',stage='missing-result')
   held[name]=value
   if child.returncode or value.get('status')!='PASSED':raise ops.Failure('QA browser checkpoint failed: '+name)
  # Respect the real Gateway login window before the existing API-only persistence fixture.
  time.sleep(65)
  held.update(inf06_sales_persistence.callback(context))
  return dict(qa=held)
 finally:full_composition.discard_private_directory(customers)
def execute():
 run=full_composition.owner_guard(ROOT);sha=local.git(ROOT,'rev-parse','HEAD');lock=local.committed_lock(ROOT,sha)
 pins={e['name']:e['revision'] for e in local.validate_lock(json.loads(lock))}
 for name,revision in pins.items():local.verify_snapshot(ROOT.parent/name,revision)
 failure=None
 try:full_composition.execute(after_healthy=callback,result_name='qa-root-result.json')
 except ops.Failure as error:failure=error
 path=run/'qa-root-result.json';root_result=json.loads(path.read_text()) if path.exists() else {}
 status='PASSED' if all(held.get(key,{}).get('status')=='PASSED' for key in ['fe09','auth16','recovery','inf06_sales_persistence']) else 'FAILED'
 result=dict(format=1,suite='qa-integrated',status=status,root_sha=sha,lock_sha256=hashlib.sha256(lock).hexdigest(),dependencies=pins,result=held,cleanup=root_result.get('cleanup','NOT RUN'),method='Real isolated services; separate integrated QA supplement; controlled transport faults explicitly labelled')
 (run/'qa-integrated-result.json').write_text(json.dumps(result,indent=2)+'\n')
 if failure or status!='PASSED' or result['cleanup']!='PASSED':raise failure or ops.Failure('QA integrated result or cleanup failed')
if __name__=='__main__':
 try:execute()
 except ops.Failure as error:
  print('FAIL QA integrated: '+str(error),file=sys.stderr);raise SystemExit(1)
