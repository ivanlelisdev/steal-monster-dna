from pathlib import Path
a=Path('thorn.py').read_text()
exec(a[:a.index('palette=')]+a[a.index('def aim('):].split('\n')[0]+'\n'+a[a.index('def view('):a.index('marker=')].split('view(hero')[0].split('b.ops.mesh')[0].split('b.data.materials')[0].split('human=')[0].split('hero=')[0]+a[a.index("b.ops.wm.open_mainfile"):].splitlines()[0])
r=sc.objects['Thornclaw'];r.animation_data.action=None
r['Jaw Open']=.5
render('Half',1,(13,-22,1),2.38,(1.48,0,3.12))
