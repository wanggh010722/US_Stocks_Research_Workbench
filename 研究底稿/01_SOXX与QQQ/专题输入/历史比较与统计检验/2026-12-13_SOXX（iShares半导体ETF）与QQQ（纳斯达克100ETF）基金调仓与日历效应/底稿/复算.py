from pathlib import Path as P
import io
root=P(__file__).parent
for i in [1,2,3,4,5,7,8]:
 env={}
 exec((root/'公共.py').read_text(encoding='utf8'),env)
 def compare(i,n,v,cols=None):
  pd=env['pd']
  if not isinstance(v,pd.DataFrame):v=pd.DataFrame(v,columns=cols.split() if cols else None)
  actual=pd.read_csv(io.StringIO(v.to_csv(index=False,float_format='%.9g')))
  pd.testing.assert_frame_equal(actual,env['get'](i,n),rtol=1e-7,atol=1e-8)
  print(i,n,len(actual))
 env['save']=compare
 exec(env['read'](env['b'](i)/'计算.py'),env)
