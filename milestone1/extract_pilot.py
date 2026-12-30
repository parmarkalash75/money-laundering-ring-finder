"""Copy each script out of the pilot document, unchanged."""
import re,sys,pathlib
s=pathlib.Path(sys.argv[1]).read_text()
for n,c in re.findall(r"^## (\w+\.py)\n\n```python\n(.*?)^```",s,re.S|re.M): pathlib.Path(sys.argv[2],n).write_text(c); print(n,len(c))
