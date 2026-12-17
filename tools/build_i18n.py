"""Embed the Insights phrase table into frontend/index.html between the TX markers."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from insights_i18n import T
tx = {l: {k: v[i] for k, v in T.items()} for i, l in enumerate(['af', 'zu', 'tn'])}
js = "/*TX-BEGIN*/\nconst TX = " + json.dumps(tx, ensure_ascii=False, separators=(',', ':')) + ";\n/*TX-END*/"
p = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'index.html')
s = open(p, encoding='utf-8').read()
if '/*TX-BEGIN*/' in s:
    s = re.sub(r'/\*TX-BEGIN\*/.*?/\*TX-END\*/', lambda m: js, s, flags=re.S)
else:
    raise SystemExit('markers missing')
open(p, 'w', encoding='utf-8').write(s)
print('embedded', len(T), 'phrases')
