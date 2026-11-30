from value_common import *
rows=[]
for k in range(3):
    with (OUT/f'outer{k}_banks.pkl').open('rb') as file:banks=pickle.load(file)
    for w in banks[1.]:
        if w.cohort!='qualified':continue
        s=PRO['scenarios'][0];a=replay(w,s,k,loss='cov');b=q2.run(w,5,2,.1)
        e0=float(np.mean(np.sum((a[1:,:3]-w.z[1:])**2,axis=1)));e1=float(np.mean(np.sum((b[1:,:3]-w.z[1:])**2,axis=1)))
        item=meta(w);item.update(fold=k,changed=bool(np.any(a[:,7]!=b[:,7])),v2_uniform_proxy=float(np.mean(3*a[1:,3])),v1_uniform_proxy=float(np.mean(3*b[1:,3])),v2_MSE=e0,v1_MSE=e1,v2_requests=','.join(map(str,np.flatnonzero(a[:,7]))),v1_requests=','.join(map(str,np.flatnonzero(b[:,7]))));rows.append(item)
f=pd.DataFrame(rows);f.to_csv(OUT/'clock_weight_diagnostic.csv',index=False,encoding='utf-8-sig');w=weights(f)
save(OUT/'clock_weight_summary.json',dict(changed_fraction=float(w@f.changed),proxy_difference_v2_minus_v1=float(w@(f.v2_uniform_proxy-f.v1_uniform_proxy)),v2_MSE=float(w@f.v2_MSE),v1_MSE=float(w@f.v1_MSE),note='v2 matches checkpoint metric; small timing/weight tie differences can change nearly equivalent covariance schedules'))
print('clock comparison saved',flush=True)
