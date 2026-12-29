lock=b(8)/'20261213首次登记.csv'
x=pd.read_csv(lock)
end=pd.bdate_range('2026-12-14',periods=126,freq='C',holidays=['2026-12-25','2027-01-01','2027-01-18','2027-02-15','2027-03-26','2027-05-31'])
x['预计到期']=[str(end[i-1].date()) for i in x.窗]
for k in ['实际收益','相对收益','本金最低','最大回撤','误差','原因']:x[k]=None
out=b(8)/'首期待复盘.csv'
if not out.exists():save(8,'首期待复盘',x)
print(x[x.模型=='联合'].groupby(['基金','窗']).预计到期.first())
print(x[(x.模型=='常数')&(x.阈==20)][['基金','窗','概率']])
