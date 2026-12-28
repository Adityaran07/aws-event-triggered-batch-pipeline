import json, statistics, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
R='/home/hatch/workspace/projects/aws-pipeline-journal/repo'
res=f'{R}/experiments/results'; out=f'{R}/manuscript/figures'; os.makedirs(out,exist_ok=True)
local=json.load(open(f'{res}/local_block1_summary.json'))
ec2=json.load(open(f'{res}/ec2_summary.json'))
lam=json.load(open(f'{res}/lambda_block2_all.json'))
lam1=json.load(open(f'{res}/lambda_block1_all.json'))
sizes=[10000,100000,500000]; labels=['10k','100k','500k']
def get(d,cfg,s): return next(x for x in d if x['config']==cfg and x['rows']==s)
def lam_stats(data,s):
 t=sorted(r['runtime_sec'] for r in data if r['rows_in']==s)
 q=np.percentile(t,[25,50,75],method='linear'); return q,t
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':300})
colors={'Local':'#4C78A8','EC2 t3.micro':'#F58518','Lambda 512 MB':'#54A24B'}
# Fig1 runtime grouped bars log
fig,ax=plt.subplots(figsize=(7,4.2)); x=np.arange(3); w=.25
series={'Local':[get(local,'full',s)['runtime_median_sec'] for s in sizes],
'EC2 t3.micro':[get(ec2,'full',s)['runtime_median_sec'] for s in sizes],
'Lambda 512 MB':[lam_stats(lam,s)[0][1] for s in sizes]}
iqrs={'Local':[get(local,'full',s)['runtime_iqr_sec'] for s in sizes],
'EC2 t3.micro':[get(ec2,'full',s)['runtime_iqr_sec'] for s in sizes],
'Lambda 512 MB':[[lam_stats(lam,s)[0][0],lam_stats(lam,s)[0][2]] for s in sizes]}
for i,(k,v) in enumerate(series.items()):
 err=[[v[j]-iqrs[k][j][0] for j in range(3)],[iqrs[k][j][1]-v[j] for j in range(3)]]
 ax.bar(x+(i-1)*w,v,w,label=k,color=colors[k],yerr=err,capsize=3,error_kw={'lw':.8})
 for j,val in enumerate(v): ax.text(x[j]+(i-1)*w,val*1.18,f'{val:.2f}',ha='center',fontsize=8)
ax.set_yscale('log'); ax.set_xticks(x,labels); ax.set_xlabel('Input rows'); ax.set_ylabel('Median pipeline runtime (s, log scale)')
ax.set_title('Runtime by execution mode (full pipeline, n=5; whiskers = IQR)'); ax.legend(frameon=False); ax.grid(axis='y',alpha=.25,which='both')
fig.tight_layout(); fig.savefig(f'{out}/fig1_runtime_comparison.png',dpi=300); fig.savefig(f'{out}/fig1_runtime_comparison.pdf'); plt.close(fig)
# Fig2 validation overhead
fig,axes=plt.subplots(1,2,figsize=(7,3.8),sharey=True)
for ax,data,name in zip(axes,[local,ec2],['Local','EC2 t3.micro']):
 full=[get(data,'full',s)['runtime_median_sec'] for s in sizes]; nv=[get(data,'no_validation',s)['runtime_median_sec'] for s in sizes]
 ax.bar(x-w/2,full,w,label='Full',color='#4C78A8'); ax.bar(x+w/2,nv,w,label='No validation',color='#B279A2')
 for j in range(3):
  oh=(full[j]/nv[j]-1)*100; ax.text(x[j],max(full[j],nv[j])*1.25,f'+{oh:.0f}%',ha='center',fontsize=9,fontweight='bold')
 ax.set_yscale('log'); ax.set_xticks(x,labels); ax.set_xlabel('Input rows'); ax.set_title(name); ax.grid(axis='y',alpha=.25,which='both')
axes[0].set_ylabel('Median runtime (s, log scale)'); axes[0].legend(frameon=False)
fig.suptitle('Validation overhead (full vs no-validation, n=5)'); fig.tight_layout()
fig.savefig(f'{out}/fig2_validation_overhead.png',dpi=300); fig.savefig(f'{out}/fig2_validation_overhead.pdf'); plt.close(fig)
# Costs
bytes_in={10000:504695,100000:5046733,500000:25234244}
overhead=1.65; costs={}
for s in sizes:
 med=lam_stats(lam,s)[0][1]; billed=med+overhead
 c=0.5*billed*0.0000166667+0.20/1e6
 costs[s]={'median':med,'billed':billed,'cost':c,'per_gb':c/(bytes_in[s]/1e9),'breakeven':8.176/c}
print(costs)
# Fig3 break-even: monthly cost vs runs/month log x
fig,ax=plt.subplots(figsize=(7,4.2)); runs=np.logspace(1,6,200)
for s,c in zip(sizes,['#54A24B','#4C78A8','#E45756']):
 ax.plot(runs,runs*costs[s]['cost'],label=f"Lambda {s//1000}k rows/run (${costs[s]['cost']:.6f}/run)",color=c,lw=2)
 ax.plot([costs[s]['breakeven']],[8.176],'o',color=c)
 off={10000:(-58,-16),100000:(-20,8),500000:(4,6)}[s]; ax.annotate(f"{costs[s]['breakeven']:,.0f}",(costs[s]['breakeven'],8.176),textcoords='offset points',xytext=off,fontsize=8)
ax.axhline(8.176,color='#F58518',ls='--',lw=2,label='EC2 t3.micro always-on ($8.18/month)')
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('Runs per month (log scale)'); ax.set_ylabel('Monthly compute cost (USD, log scale)')
ax.set_title('Lambda vs always-on EC2 break-even (ap-south-1 list prices)'); ax.legend(frameon=False,fontsize=8); ax.grid(alpha=.25,which='both')
fig.tight_layout(); fig.savefig(f'{out}/fig3_cost_breakeven.png',dpi=300); fig.savefig(f'{out}/fig3_cost_breakeven.pdf'); plt.close(fig)
json.dump({'series':series,'iqrs':{k:[list(map(float,v)) for v in vv] for k,vv in iqrs.items()},'costs':{str(k):v for k,v in costs.items()}},open('/tmp/fig_numbers.json','w'),indent=2)
print(series)
