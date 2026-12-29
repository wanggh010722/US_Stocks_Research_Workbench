"""为两个桌面客户端提供与网页一致的本地选段与候选生成入口。"""
import argparse,json
from research import Research,ROOT,Vault
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('key')
    parser.add_argument('range')
    parser.add_argument('--generate',metavar='STAMP')
    args=parser.parse_args()
    lab=Research(Vault(ROOT/'个人资料库'),ROOT/'分析方法库')
    if args.generate:
        result=lab.dispatch('package',dict(key=args.key,range=args.range,stamp=args.generate))
        result['file']=str(lab.root/'书籍候选'/args.key/args.generate/'candidate.zip')
    else:
        result=lab.dispatch('plan',vars(args))
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()

