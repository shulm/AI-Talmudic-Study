from pathlib import Path
import json
O=Path(__file__).resolve().parent
ns={'__file__':str(O/'verify061.py'),'__name__':'verify061_generator'}
exec(compile((O/'verify061.py').read_bytes(),str(O/'verify061.py'),'exec'),ns)
result=ns['run']()
with (O/'RECHECK.json').open('x',encoding='utf-8') as f:f.write(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print('PASS_EXACT061_REPAIR_RECHECK_GENERATED')
