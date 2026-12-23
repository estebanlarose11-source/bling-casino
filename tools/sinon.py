# repère les « else » qui se rattachent au mauvais « if » : une ligne « if a: … if b: … » suivie d'un else au même niveau (GDScript le donne au dernier if)
import re, glob, sys
n = 0
for f in glob.glob('godot/scripts/*.gd') + glob.glob('godot/outils/*.gd'):
    L = open(f).read().split('\n')
    for i in range(len(L) - 1):
        m = re.match(r'\t*', L[i]).group()
        if re.match(m + r'(else|elif)\b', L[i + 1]) and re.match(m + r'(if|elif|else)\b', L[i]):
            r = re.sub(r'func\([^)]*\)[^:]*:', 'F', L[i][len(m):]); r = re.sub(r'"[^"]*"', '', r)
            if len(re.findall(r'(?:^|[;:] *)(?:if|elif)\b[^;]*?(?=:)', r)) > 1: n += 1; print(f, i + 1, L[i].strip()[:200])
print(n, 'cas')
