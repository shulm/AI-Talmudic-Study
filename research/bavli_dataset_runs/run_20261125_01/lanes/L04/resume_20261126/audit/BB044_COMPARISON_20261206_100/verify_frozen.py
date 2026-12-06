import pathlib,json,hashlib,subprocess,sys
O=pathlib.Path(__file__).parent;m=json.loads((O/'FINAL_MANIFEST.json').read_text(encoding='utf8'))
for n,h in m['files'].items():assert hashlib.sha256((O/n).read_bytes()).hexdigest()==h,n
subprocess.run([sys.executable,'-B','-X','utf8',str(O/'own_verify.py')],check=True)
print('FROZEN_COMPARISON_VERIFY_PASS',hashlib.sha256((O/'FINAL_MANIFEST.json').read_bytes()).hexdigest())
