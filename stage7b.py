"""Sabit tahminlerden ölçümler. Özel ZIP dosyaları için run() işlevine bakın."""
from pathlib import Path
import hashlib,zipfile,json
import numpy as np,pandas as pd
from PIL import Image
import cv2
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

def ratio(a,b):return a/b if b else np.nan
def read(z,k):return pd.read_csv(z.open(k+'.csv'),dtype={'sequence':str})
def measure(p):
    cm=np.zeros((2,3),dtype=int)
    assert set(p.prediction)<=set([-1,0,1])
    np.add.at(cm,(p.label.values,p.prediction.values),1)
    (tn,fp,u),(fn,tp,w)=cm.tolist()
    n0,n1=cm.sum(axis=1)
    return dict(n0=n0,n1=n1,accuracy=(tp+tn)/len(p),balanced_accuracy=(ratio(tp,n1)+ratio(tn,n0))/2,
                precision=ratio(tp,tp+fp),recall=ratio(tp,n1),f1=ratio(2*tp,2*tp+fp+fn+w),coverage=1-(u+w)/len(p),
                true0_pred0=tn,true0_pred1=fp,true0_none=u,true1_pred0=fn,true1_pred1=tp,true1_none=w)
def run(lock,archives,root,out):
    lock,root,out=map(Path,[lock,root,out])
    out.mkdir(exist_ok=True,parents=True)
    def write(name,df):df.to_csv(out/(name+'.csv'),index=False,na_rep='NA',float_format='%.15g')
    for line in (lock/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split()
        assert Path(name).name==name and hashlib.sha256((lock/name).read_bytes()).hexdigest()==digest
    pred=pd.read_csv(lock/'predictions.csv',dtype={'sequence':str})
    split=pd.read_csv(lock/'split.csv',dtype={'sequence':str})
    val=pd.read_csv(lock/'validation_metrics.csv')
    rows=[]
    for (m,d,g),p in pred.groupby(['method','experiment','split']):
        saved=val[(val.method==m)&(val.experiment==d)].iloc[0]
        res=measure(p)
        if g=='val':assert all(np.isclose(saved[k],v,equal_nan=True) for k,v in res.items())
        if saved.unit=='frame':
            assert set(zip(p.sequence,p.frame))==set(zip(split[split.split==g].sequence,split[split.split==g].frame))
        rows.append(dict(method=m,experiment=d,unit=saved.unit,split=g,dimension=saved.dimension,**res))
    metrics=pd.DataFrame(rows)
    assert len(metrics)==64
    write('metrics',metrics)
    wide=metrics.pivot(index=['method','experiment','unit','dimension'],columns='split',values=['balanced_accuracy','f1'])
    wide.columns=['_'.join(k) for k in wide.columns]
    wide['delta_pp']=100*(wide.balanced_accuracy_test-wide.balanced_accuracy_val)
    write('validation_vs_test',wide.reset_index())
    A,AM,B,BM=map(zipfile.ZipFile,archives)
    ft={m:read(z,m+'_frames').set_index(['sequence','frame']) for m,z in [('A',A),('B',B)]}
    def tif(path):
        with Image.open(root/path) as im:return np.asarray(im)
    seg=[];matches=[];coverage=[]
    for r in split[split.split.isin(['val','test'])].itertuples():
        s,i=r.sequence,r.frame
        st=tif(r.st_path)>0
        nt=r.tra_count
        if r.split=="test":
            traj=tif(r.tra_path)
            assert len(np.unique(traj[traj>0]))==nt
        gt=None
        if r.split=='test' and r.gt:
            gt=tif(r.gt_path)
            ids=np.unique(gt[gt>0])
            coverage.append(dict(sequence=s,frame=i,gt_objects=len(ids),tra_objects=nt,full_frame_verified=False))
        for m,z in [('A',AM),('B',BM)]:
            fr=ft[m].loc[(s,i),:]
            lab=cv2.imdecode(np.frombuffer(z.read(f'labels/{s}/t{i:03}.png'),np.uint8),-1)
            assert lab.shape==st.shape and lab.max()==fr['count']
            mask=lab>0
            tp=int((mask&st).sum());fp=int(mask.sum())-tp;fn=int(st.sum())-tp
            seg.append(dict(method=m,split=r.split,sequence=s,frame=i,pixel_ref='ST',count_ref='TRA',tp=tp,fp=fp,fn=fn,
                dice=ratio(2*tp,2*tp+fp+fn),iou=ratio(tp,tp+fp+fn),precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),
                count=int(lab.max()),reference_count=nt,error=int(lab.max())-nt,ms=fr.ms))
            if gt is not None:
                areas=np.bincount(lab.ravel());cand=[]
                for j in ids:
                    pix=lab[gt==j];inter=np.bincount(pix)
                    for k in np.flatnonzero(inter):
                        if k==0:continue
                        score=inter[k]/(len(pix)+areas[k]-inter[k])
                        if score>=.5:cand.append((float(score),int(j),int(k)))
                used=set();pairs={}
                for score,j,k in sorted(cand,key=lambda t:(-t[0],t[1],t[2])):
                    if j not in pairs and k not in used:
                        pairs[j]=(k,score);used.add(k)
                for j in ids:
                    k,score=pairs.get(j,(None,np.nan))
                    matches.append(dict(method=m,sequence=s,frame=i,gt_id=j,object_id=k,iou=score,dice=2*score/(1+score)))
                coverage[-1][m+'_matched']=len(used)
                coverage[-1][m+'_unmatched_predictions']=int(lab.max())-len(used)
    seg=pd.DataFrame(seg)
    previous=read(B,'segmentation_val')
    assert len(seg)==132
    for k in ['dice','iou','precision','recall','count','error','ms']:
        keys=['method','sequence','frame']
        assert np.allclose(previous.sort_values(keys)[k],seg.query("split=='val'").sort_values(keys)[k])
    summary=[]
    for (m,g),p in seg.groupby(['method','split']):
        for s,t in [('01',p[p.sequence=='01']),('02',p[p.sequence=='02']),('all',p)]:
            e=t.error
            summary.append(dict(method=m,split=g,sequence=s,n=len(t),pixel_ref='ST',count_ref='TRA',**t[['dice','iou','precision','recall','ms']].mean().to_dict(),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),exact=(e==0).mean()))
    write('segmentation',seg);write('segmentation_summary',pd.DataFrame(summary))
    write('gt_test_coverage',pd.DataFrame(coverage))
    mt=pd.DataFrame(matches);mt['object_id']=mt.object_id.astype('Int64');write('gt_test_pairs',mt)
    plot(metrics,seg,out)
def plot(metrics,seg,out):
    experiments=['D06','D07','D12','D14','D15','D16']
    colors=LinearSegmentedColormap.from_list('teal',['#edf4f5','#006c72'])
    fig,axes=plt.subplots(3,4,figsize=(13,10))
    for j,d in enumerate(experiments):
        for idx,m in enumerate('AB'):
            ax=axes[j//2,(j%2)*2+idx]
            t=metrics.query("split=='test' and experiment==@d and method==@m").iloc[0]
            a=np.array([[t.true0_pred0,t.true0_pred1],[t.true1_pred0,t.true1_pred1]],int)
            assert t.coverage==1
            rel=a/a.sum(axis=1,keepdims=True)
            ax.imshow(rel,vmin=0,vmax=1,cmap=colors)
            for y,x in np.ndindex((2,2)):
                ax.text(x,y,str(a[y,x]),ha='center',va='center',color='white' if rel[y,x]>.55 else '#153346',fontsize=15,weight='bold')
            ax.set(xticks=[0,1],yticks=[0,1],xticklabels=['01','02'],yticklabels=['01','02'])
            ax.set_title(m+' · '+d+'   /   '+('Kare' if t.unit=='frame' else 'Çekirdek'),fontsize=11,weight='bold')
            for edge in ax.spines.values():edge.set_visible(False)
    fig.suptitle('Test kümesi   |   Karışıklık matrisleri',weight='bold',fontsize=17,y=.98)
    fig.text(.5,.93,'Satır gerçek sekansı, sütun tahmini gösterir. Sayılar örnek adedi, renkler satır içindeki orandır.',ha='center')
    fig.tight_layout(rect=(.02,.01,.98,.91),h_pad=1.8)
    fig.savefig(out/'confusion_test.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(10,6),layout='constrained')
    for ax,s in zip(axes,['01','02']):
        t=seg.query("split=='test' and sequence==@s")
        a=t[t.method=='A']
        ax.plot(a.frame,a.reference_count,'k.-',label='TRA')
        for m,color in zip('AB',['#cf5427','#00767a']):
            b=t[t.method==m];ax.plot(b.frame,b['count'],'o--',color=color,label=m,ms=4)
        ax.set(xticks=a.frame,title='Sekans '+s+' · Test',ylabel='Çekirdek sayısı',xlabel='Kare');ax.legend(ncol=3);ax.grid(alpha=.2)
    fig.savefig(out/'counts_test.png',dpi=160);plt.close(fig)
