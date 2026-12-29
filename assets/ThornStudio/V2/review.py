from pathlib import Path
lines=Path('thorn.py').read_text(encoding='utf-8-sig').splitlines()
exec('\n'.join(lines[:5]+lines[7:9]+[lines[290]]+lines[300:311]+[lines[354]]))
for n,f,pos in [('Closed',1,hero),('Bite',25,(12,-23,1)),('Neutral',1,(22,-16,3)),('Combat',12,hero),('Stride',85,hero),('Icon',1,hero)]:
 render(n,f,pos,3.05 if n in ('Closed','Bite') else 8.65,(1.34,0,3.22) if n in ('Closed','Bite') else (.153,0,2.42),(152,114) if n=='Icon' else (720,540))
