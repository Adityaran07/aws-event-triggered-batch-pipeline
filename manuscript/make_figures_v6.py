import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, os
out='manuscript/figures'; os.makedirs(out,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':300})
# Fig1 categorical x, no log minor ticks
mem=[512,1024,1769,3008]; x=np.arange(4)
fig,ax=plt.subplots(figsize=(7,4.2))
ax.plot(x,[2.938,1.544,0.904,0.878],'o-',label='100,000 rows (sweep n=5)')
ax.plot(x,[15.422,7.910,4.625,4.499],'s-',label='500,000 rows (sweep n=5)')
ax.annotate('0.904s',(2,0.904),xytext=(6,6),textcoords='offset points',fontsize=9)
ax.annotate('4.625s',(2,4.625),xytext=(6,6),textcoords='offset points',fontsize=9)
ax.set_xticks(x,[str(m) for m in mem]); ax.set_xlabel('Lambda memory (MB)'); ax.set_ylabel('Median runtime (s)')
ax.set_title('Lambda memory scaling, balanced sweep'); ax.legend(frameon=False); ax.grid(alpha=.25); ax.set_ylim(0,16.5)
fig.tight_layout(); fig.savefig(f'{out}/fig1_lambda_sweep.png',dpi=300); fig.savefig(f'{out}/fig1_lambda_sweep.pdf'); plt.close(fig)
# Fig2 linear
labels=['100k','500k']; series={'Local':[1.269,4.968],'EC2 self-terminating':[0.985,4.880],'Lambda 512 MB':[2.938,15.422],'Lambda 1769 MB (n=15)':[0.870,4.504]}
fig,ax=plt.subplots(figsize=(7,4.2)); x=np.arange(2); w=.19
for i,(k,v) in enumerate(series.items()):
 b=ax.bar(x+(i-1.5)*w,v,w,label=k)
 for rect,val in zip(b,v): ax.text(rect.get_x()+rect.get_width()/2,val+.35,f'{val:.2f}',ha='center',fontsize=8)
ax.set_xticks(x,labels); ax.set_xlabel('Input rows'); ax.set_ylabel('Median runtime (s, linear scale)')
ax.set_title('Runtime by measured execution mode'); ax.legend(frameon=False,fontsize=8); ax.grid(axis='y',alpha=.25); ax.set_ylim(0,17.5)
fig.tight_layout(); fig.savefig(f'{out}/fig2_runtime_comparison.png',dpi=300); fig.savefig(f'{out}/fig2_runtime_comparison.pdf'); plt.close(fig)
# Fig4 with EBS lines
fig,ax=plt.subplots(figsize=(7,4.4)); runs=np.logspace(2,6,300); lam=8.176/59074  # manuscript break-even, cost approx $0.000138/run
ax.plot(runs,runs*lam,label='Lambda compute, SQLite sink (1769 MB, 500k rows)',lw=2)
scen=[(8.176,'EC2 always-on compute $8.176/mo','tab:red','-'),(8.906,'EC2 always-on + EBS $8.906/mo','tab:red','--'),(0.336,'EC2 modelled scheduled 1h/day $0.336/mo','tab:green','-'),(1.066,'EC2 modelled scheduled + EBS $1.066/mo','tab:green','--')]
for y,label,c,ls in scen:
 ax.axhline(y,label=label,color=c,ls=ls,lw=1.6); be=y/lam; ax.plot([be],[y],'o',color='black',ms=4)
 off=(-62,-14) if y==8.176 else (5,5)
 ax.annotate(f'{be:,.0f}/mo',(be,y),xytext=off,textcoords='offset points',fontsize=8)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('Runs per month'); ax.set_ylabel('Monthly compute cost (USD)')
ax.set_title('Lambda vs EC2 operating scenarios (scheduled = modelled)'); ax.legend(frameon=False,fontsize=8,loc='upper left'); ax.grid(alpha=.25,which='both')
fig.tight_layout(); fig.savefig(f'{out}/fig4_cost_scenarios.png',dpi=300); fig.savefig(f'{out}/fig4_cost_scenarios.pdf'); plt.close(fig)
print('figs done', [y/lam for y, *_ in scen])
