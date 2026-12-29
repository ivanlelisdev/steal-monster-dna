from pathlib import Path
t=Path('../frost.py').read_text()
i=t.index(' def eye(');j=t.index(" profile('Whisker pad",i)
t=t[:i]+""" def lens(n,m,y,z,w,h,dep,outline=ring(16,1)):
  rows=[]
  for off,k in [(dep-.061,.85),(dep,1),(dep+.016,.91)]:
   row=[]
   for u,v in outline:
    r=y+u*w*k
    row.append((2.508-.689*(r-.449)+off,s*r,z+v*h*k))
   rows.append(row)
  return loft(n,rows,m,[head]*3,.009)
 shape=[(-1,-.21),(-.58,.02),(.24,.58),(.975,1),(.98,.26),(.818,-.46),(.383,-.92),(-.098,-1),(-.58,-.794),(-.878,-.494)]
 lens('Eye surround',shade,.474,3.009,.307,.232,.003,shape)
 lens('Orbit',ink,.474,3.007,.293,.213,.027,shape)
 lens('Iris',gem,.448,2.961,.137,.131,.054)
 lens('Pupil',ink,.422,3.003,.079,.091,.074)
 lens('Light',light,.485,3.022,.033,.039,.099)
 lens('Glacier spark',light,.403,2.896,.014,.018,.096)
 # Raised sweeping brow, underside follows the eye opening.
 rows=[]
 for x,y,z,h,r in [(2.704,.072,3.015,.045,.043),(2.728,.156,3.056,.093,.088),(2.618,.327,3.163,.125,.11),(2.405,.563,3.298,.138,.134),(2.111,.821,3.417,.101,.108),(1.825,.963,3.536,.013,.016)]:
  rows.append([(x+r*a,s*(y+.044*c),z+h*c) for a,c in ring(10,.81)])
 loft('Glacial brow'+l,rows,snow,[head]*len(rows),.015)
 tuft('Blaze',snow,head,(2.634,s*.118,3.076),(1.512,s*.655,3.898),.212,.179,(.9,s*.36,.8))
""" +t[j:]
i=t.index(" saber=profile");j=t.index(" for f in saber",i)
t=t[:i]+""" saber=profile('Saber',ivory,head,[(x,s*y,z,w,d) for x,y,z,w,d in [(2.511,.426,2.655,.153,.126),(2.557,.449,2.532,.202,.148),(2.552,.466,2.337,.207,.153),(2.513,.476,2.089,.18,.135),(2.448,.465,1.841,.145,.104),(2.351,.427,1.615,.097,.072),(2.267,.359,1.452,.047,.036),(2.205,.305,1.371,.012,.011)]],True,ring(12,.93),.012)
""" +t[j:]
t=t.replace('2.929,0,2.856,.18,.116','2.973,0,2.856,.202,.116').replace('2.853,0,2.86,.248,.167','2.886,0,2.86,.264,.156')
t=t.replace('2.412,s*.269,2.72,.32,.223','2.412,s*.243,2.695,.301,.213').replace('2.651,s*.241,2.746,.272,.206','2.674,s*.222,2.718,.291,.209').replace('2.81,s*.179,2.729,.19,.157','2.829,s*.183,2.69,.226,.161').replace('2.86,s*.087,2.724,.103,.092','2.918,s*.117,2.691,.131,.107')
t=t.replace('2.739,s*.093,2.422','2.739,s*.093,2.446')
t=t.replace("tuft('Brow ice',snow,head,(2.39,.54*s,3.092),(1.09,.954*s,3.568),.218,.159,(.48,s,.35))","tuft('Brow ice',snow,head,(2.286,.586*s,3.169),(1.026,1.105*s,3.743),.244,.203,(.48,s,.35))")
t=t.replace("tuft('Crown crystal',sky,head,(2.211,0,3.283),(1.061,0,4.003),.235,.238)","tuft('Crown crystal',sky,head,(2.357,0,3.211),(1.026,0,4.375),.306,.297)").replace("1.175,0,3.971","1.175,0,4.298")
t=t.replace("1.146,s*.69,3.831","1.105,s*.754,4.026")
t=t.replace("1.061,s*1.376,3.039),.224,.172","1.14,s*1.51,3.167),.256,.224").replace("1.096,s*1.39,2.451),.197,.171","1.046,s*1.498,2.47),.239,.216")
t=t.replace("1.434,s*1.051,1.994),.187,.157","1.335,s*1.215,2.019),.233,.193")
t=t.replace("tuft('Temple stripe',fur","tuft('Temple stripe',snow")
t=t.replace('1.916,s*.594,2.865','2.103,s*.504,2.936').replace('1.871,s*.649,2.751','2.114,s*.559,2.784')
t=t.replace("tuft('Ridge',snow","tuft('Ridge',fur")
t=t.replace("render('Reference',34,hero,8.31,center)","""if '--test' in sys.argv:
 for n,pos in [('Portrait',(25,0,.75)),('Profile',(17,-24,1.3))]:
  render(n,34,pos,4.56,(1.62,0,2.88),(480,372))
 sys.exit()
render('Reference',34,hero,8.31,center)""")
Path('frost.py').write_text(t)
