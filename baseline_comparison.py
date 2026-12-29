from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent
out = root / 'testing' / 'results'
out.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(root / 'dataset' / 'clean_agriculture_dataset.csv')

def proposed(row):
    t,h,s,r = row.temperature,row.humidity,row.soil_moisture,row.rainfall
    if r >= 5: return 0
    if s < 20: return 1
    if s < 35 and t >= 30 and h < 60: return 1
    return 0

df['baseline'] = (df.soil_moisture < 30).astype(int)
df['proposed'] = df.apply(proposed, axis=1)
n=len(df); b=int(df.baseline.sum()); p=int(df.proposed.sum())
metrics={'Total records':n,'Baseline irrigation':b,'Proposed irrigation':p,'Baseline only':int(((df.baseline==1)&(df.proposed==0)).sum()),'Proposed only':int(((df.baseline==0)&(df.proposed==1)).sum()),'Agreement (%)':100*(df.baseline==df.proposed).mean(),'Reduction (%)':100*(b-p)/b if b else None,'Synthetic label consistency (%)':100*(df.proposed==df.irrigation_needed).mean()}
for k,v in metrics.items(): print(f'{k}: {v}')
pd.Series(metrics,name='value').to_csv(out/'evaluation_summary.csv')
df.to_csv(out/'comparison_records.csv',index=False)
def save(name):
    plt.tight_layout(); plt.savefig(out/name,dpi=180); plt.close()
plt.figure(); plt.bar(['Baseline','Proposed'],[b,p]); plt.ylabel('Irrigation recommendations'); plt.title('Baseline vs proposed'); save('baseline_comparison.png')
plt.figure(); plt.pie([p,n-p],labels=['Required','Not required'],autopct='%1.1f%%'); plt.title('Proposed irrigation decisions'); save('irrigation_distribution.png')
plt.figure();
for value,label in [(0,'Not required'),(1,'Required')]:
    subset=df[df.proposed==value]; plt.scatter(subset.rainfall,subset.soil_moisture,s=12,alpha=.5,label=label)
plt.xlabel('Rainfall (mm)'); plt.ylabel('Soil moisture (%)'); plt.legend(); plt.title('Rainfall and soil moisture'); save('environmental_analysis.png')
print('Results saved in',out)
