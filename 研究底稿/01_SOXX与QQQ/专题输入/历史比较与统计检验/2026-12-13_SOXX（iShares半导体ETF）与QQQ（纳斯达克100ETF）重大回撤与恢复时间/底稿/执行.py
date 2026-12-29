from pathlib import Path
import sys
sys.dont_write_bytecode=True
main=Path(__file__).resolve().parent
def execute(n):
 exec((main/(n+'.py')).read_text(encoding='utf8'),globals())
execute('公共')
for stage in ['回撤','领先','经营','技术','配置','补充']:
 execute(stage)
if '--word' in sys.argv:
 for stage in ('报告1','报告2','报告3','报告4'):execute(stage)
execute('验收')
