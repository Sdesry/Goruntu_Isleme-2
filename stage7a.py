"""Aşama 7A. Yalnız doğrulama ölçütleri hesaplanır."""
import json,zipfile,sys
from pathlib import Path
import pandas as pd
import numpy as np

def read(z,k):
    return pd.read_csv(z.open(k+'.csv'),dtype={'sequence':str})
def ratio(n,d):return n/d if d else np.nan
def metrics(p):
    assert set(p.split)=={'val'}
    y=p.label.to_numpy();v=p.prediction.to_numpy()
    tp=sum((y==1)&(v==1));tn=sum((y==0)&(v==0))
    fp=sum((y==0)&(v==1));fn=sum((y==1)&(v!=1))
    n0=sum(y==0);n1=sum(y==1)
    return dict(n0=n0,n1=n1,accuracy=(tp+tn)/len(y),balanced_accuracy=(ratio(tn,n0)+ratio(tp,n1))/2,
                precision=ratio(tp,tp+fp),recall=ratio(tp,n1),f1=ratio(2*tp,2*tp+fp+fn),coverage=np.mean(v>=0),
                true0_pred0=tn,true0_pred1=fp,true0_none=sum((y==0)&(v<0)),true1_pred0=sum((y==1)&(v==0)),true1_pred1=tp,true1_none=sum((y==1)&(v<0)))
def vote(p,frame_rows,exp):
    groups={(s,i):g for (s,i),g in p.groupby(['sequence','frame'])}
    rows=[]
    for r in frame_rows.itertuples():
        g=groups.get((r.sequence,r.frame))
        n0=n1=0;d0=d1=np.nan
        if g is None or len(g)==0:pred,reason=-1,'no_decision'
        else:
            n0=int((g.prediction==0).sum());n1=len(g)-n0
            d0=g.d0.mean();d1=g.d1.mean()
            if n0!=n1:pred,reason=int(n1>n0),'majority'
            elif d0!=d1:pred,reason=int(d1<d0),'mean_distance'
            else:pred,reason=0,'tie_class0'
        rows.append(dict(method=r.method,experiment=exp,unit='frame',sequence=r.sequence,frame=r.frame,split=r.split,label=r.label,
            prediction=pred,n0=n0,n1=n1,mean_d0=d0,mean_d1=d1,reason=reason))
    return pd.DataFrame(rows)
def run(z1,z5,z6,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(z1) as one,zipfile.ZipFile(z5) as five,zipfile.ZipFile(z6) as six:
        split=read(one,'split')
        cfg=json.loads(six.read('config.json'))
        raw=read(five,'cells');ext=read(five,'control_features')
        I,S,T=[cfg['features'][k] for k in ['intensity','shape','texture']]
        dtex=['D15_'+k for k in T]
        key=['method','sequence','frame','split','label','object_id']
        assert raw[key].equals(ext[key])
        raw=raw[key+S].join(ext[dtex])
        outputs=[];scores=[];candidates=[]
        cfg['decisions']={'distance':'euclidean','ties':'0','vote_tie':'smaller mean distance then 0','no_decision':-1,'positive':1,'D12':'validation frame balanced accuracy then smallest dimension'}
        cfg['models']={}
        for m in ['A','B']:
            params={};cfg['models'][m]=params
            cells=read(six,'z_'+m+'_cells')
            frames=read(six,'z_'+m+'_frames')
            rr=raw.loc[raw.method==m].reset_index(drop=True)
            assert cells[key].equals(rr[key])
            idx=['sequence','frame','split']
            base=split[split.split.isin(['val','test'])][idx+['label']].copy()
            base['method']=m
            assert len(base)==66 and not base.duplicated(idx).any()
            assert set(map(tuple,base[idx].values))==set(map(tuple,frames[frames.split!='train'][idx].values))
            tr=rr.split=='train'
            x=rr[S+dtex].replace([np.inf,-np.inf],np.nan)
            med=x[tr].median();x=x.fillna(med)
            avg=x[tr].mean();sd=x[tr].std(ddof=0)
            assert (sd>0).all() and med.notna().all()
            norm=rr[key].join((x-avg)/sd)
            params['D15_transform']=dict(median=med.to_dict(),mean=avg.to_dict(),scale=sd.to_dict(),constant_count=int(rr[dtex].isna().all(axis=1).sum()))
            lists=cfg['selection']['lists'][m]
            defs={'D01':I,'D02':S,'D03':T,'D04':I+S,'D05':I+T,'D06':S+T,'D07':I+S+T,
                  'D08':lists['cells']['10'],'D09':lists['cells']['5'],'D10':lists['cells']['3'],'D11':lists['cells']['1'],
                  'D13':cfg['selection']['active_columns'][m]['frames'],'D14':lists['frames']['10'],'D15':S+dtex}
            result={}
            for exp,cols in defs.items():
                frame=exp in ('D13','D14')
                df=frames if frame else norm if exp=='D15' else cells
                train=df[df.split=='train']
                cent=np.stack([train.loc[train.label==j,cols].mean().values for j in [0,1]])
                assert np.isfinite(cent).all()
                sub=df[df.split.isin(['val','test'])]
                mat=sub[cols].to_numpy()
                assert np.isfinite(mat).all()
                dist=np.linalg.norm(mat[:,None,:]-cent[None,:,:],axis=2)
                p=sub[key[:-1] if frame else key].copy()
                p['unit']='frame' if frame else 'cell'
                p['experiment']=exp
                p['d0']=dist[:,0];p['d1']=dist[:,1]
                p['prediction']=(dist[:,1]<dist[:,0]).astype(int)
                config=dict(features=cols,centres=cent.tolist())
                if exp=='D11':
                    threshold=float(cent.mean());direction=float(cent[1,0]-cent[0,0])
                    p['prediction']=((mat[:,0]-threshold)*direction>0).astype(int)
                    config.update(threshold_z=threshold,high_class=int(direction>0))
                params[exp]=config
                if frame:
                    valid=set(map(tuple,cells[['sequence','frame']].values))
                    missing=np.array([(s,i) not in valid for s,i in p[['sequence','frame']].values])
                    p.loc[missing,'prediction']=-1;p.loc[missing,['d0','d1']]=np.nan
                result[exp]=p
            options=[]
            for exp in ['D08','D09','D10']:
                voted=vote(result[exp].query("split=='val'"),base.query("split=='val'"),'D12')
                info=dict(method=m,source=exp,dimension=len(defs[exp]),**metrics(voted))
                candidates.append(info);options.append(info)
            winner=max(options,key=lambda r:(r['balanced_accuracy'],-r['dimension']))['source']
            params['D12']=dict(source=winner);params['D16']=dict(source='D15')
            for name,src in [('D12',winner),('D16','D15')]:
                result[name]=vote(result[src],base,name)
                result[name]['source']=src
            for name,p in sorted(result.items()):
                val=p[p.split=='val']
                unit=p.unit.iloc[0]
                dim=len(defs[params[name]['source'] if name in ['D12','D16'] else name])
                scores.append(dict(method=m,experiment=name,unit=unit,split='val',dimension=dim,**metrics(val)))
                outputs.append(p)
    pred=pd.concat(outputs,ignore_index=True)
    for col in ['object_id','n0','n1']:pred[col]=pred[col].astype('Int64')
    assert not pred.duplicated(['method','experiment','sequence','frame','object_id']).any()
    assert len(scores)==32 and pred.groupby(['method','experiment','split']).ngroups==64
    assert len(pred)==12*len(raw[raw.split!='train'])+8*66
    write=lambda f,n:f.to_csv(out/n,index=False,na_rep='NA',float_format='%.17g')
    write(pred,'predictions.csv');write(pd.DataFrame(scores),'validation_metrics.csv');write(pd.DataFrame(candidates),'D12_candidates.csv')
    write(split,'split.csv')
    (out/'config.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2,allow_nan=False))
    print(len(pred),'tahmin kaydı')
if __name__=='__main__':run(*sys.argv[1:])
