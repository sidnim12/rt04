"""Generate tables, diagnostic charts and a research notebook from saved forecasts."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import nbformat as nb
from .data import OUT as ROOT

out=ROOT/"accuracy"
reports=Path("research/reports")
board=pd.read_csv(out/"leaderboard.csv").set_index("model")
supplements=["tuned_neighbor","neighbor_curve","inner_blend","price_correction"]
board=pd.concat([board,*[pd.read_csv(out/(name+"_metrics.csv")).set_index("model") for name in supplements]])
base=board.loc["incumbent"]
board["gain_pp"]=100*(base.wape-board.wape)
board["relative_gain_pct"]=100*(1-board.wape/base.wape)
board["score_delta"]=board.primary-base.primary
p=pd.read_csv(out/"incumbent.csv")
attr=pd.read_csv("data/sku_attributes_history.csv").set_index("sku_id")
p["error"]=abs(p.p50-p.actual)
p["signed"]=p.p50-p.actual
p["launch_date"]=p.sku_id.map(attr.launch_date)
by=p.groupby("sku_id").error.sum().sort_values(ascending=False)
share=by.iloc[:int(np.ceil(len(by)*.1))].sum()/by.sum()
week=p.groupby("week_number")[["actual","error"]].sum()
period=pd.read_csv(out/"periods.csv").pivot(index="model",columns="origin",values="wape")
for label in supplements:
    tuned=pd.read_csv(out/(label+".csv"))
    tuned_dates=tuned.sku_id.map(attr.launch_date)
    for start,end in zip(period.columns, list(period.columns[1:])+["2026-07-06"]):
        g=tuned[(tuned_dates>=start)&(tuned_dates<end)]
        period.loc[label,start]=abs(g.actual-g.p50).sum()/g.actual.sum()
for name in board.index:
    candidate=pd.read_csv(out/(name+".csv"))
    assert candidate[["sku_id","week_number"]].equals(p[["sku_id","week_number"]])
    paired=p.assign(gain=p.error-abs(candidate.p50-p.actual)).groupby("launch_date")[["gain","actual"]].sum().to_numpy()
    ix=np.random.default_rng(42).integers(len(paired),size=(3000,len(paired)))
    sums=paired[ix].sum(1)
    board.loc[name,["wape_gain_low_pp","wape_gain_high_pp"]]=np.quantile(100*sums[:,0]/sums[:,1],[.025,.975])
from .score import resample
def score_samples(pred):
    quantiles=pred[["p10","p50","p90"]].to_numpy().reshape(-1,8,3)
    return resample(p.actual.to_numpy().reshape(-1,8),quantiles,p.launch_date.iloc[::8])
reference_scores=score_samples(p)
for name in supplements:
    candidate=pd.read_csv(out/(name+".csv"))
    board.loc[name,["primary_low","primary_high"]]=np.quantile((score_samples(candidate)-reference_scores)[1:],[.025,.975])
period.to_csv(out/"period_wape.csv")
board.sort_values("wape").to_csv(out/"comparison.csv")
def table(frame):
    return frame.to_string(float_format=lambda v:f"{v:.4f}")
def report(file,title,body):
    (reports/(file+".md")).write_text("# "+title+"\n\n"+body+"\n",encoding="utf8")
columns=["raw_wape","wape","primary","coverage","gain_pp","wape_gain_low_pp","wape_gain_high_pp","fit_predict_seconds"]
def overview(names):
    return "\n\n```text\n"+table(board.loc[names,columns])+"\n```\n"
groups=[
("OBJECTIVE_FUNCTION_COMPARISON","CatBoost training objectives",["incumbent","raw_mae","raw_median","raw_rmse","huber","poisson","bias_adjust"],"Raw MAE and median quantile target the conditional median. Squared loss targets a conditional mean on its training scale. Each estimator has its own January 2025 calibration residuals."),
("FEATURE_ENGINEERING_ABLATION","Feature ablation",["incumbent","price","calendar","marketing","momentum","interaction"],"Price and historical demand summaries use fully matured launches at each product date. Calendar uses season by subcategory. Marketing uses campaign by launch age."),
("CATBOOST_TUNING_REPORT","Depth sensitivity",["incumbent","depth4","tuned_neighbor"],"The neighbour-feature search uses the five settings in depth_grid.csv, selected on July 2024 raw WAPE. Fixed depth 6 versus 4 at 160 trees and learning rate 0.08. A wider hyperparameter search was pruned for this screen."),
("BOOSTING_MODEL_COMPARISON","Boosting comparison",["incumbent","xgb","lgb"],"All three models use log-unit regression with separate trajectory calibration. One-hot column vocabularies for the alternatives are fitted on the training rows."),
("KNN_HYBRID_RESEARCH","Neighbour research",["incumbent","neighbor","neighbor_curve","residual","selective","shape","novelty","gower5","gower12","gower25","custom5","custom12","custom25"],"K1 adds neighbour totals. K2 uses July 2024 out-of-time residuals. K3 uses a fixed near-distance gate. K4 transfers local shape. K5 retains the earlier comparables study for explanations only. K6 adds material frequency. The standalone k screen uses identical inverse-distance weights."),
("ENSEMBLE_RESEARCH","Forecast blends",["incumbent","xgb","blend","inner_blend","price_correction","selective"],"The fixed blend combines CatBoost with XGBoost. The inner-selected blend combines CatBoost with LightGBM equally in units. Each has its own calibration. No outer-fold weight optimization.")]
for file,title,names,body in groups:
    report(file,title,body+overview(names))
diag=f"The highest-error 10% of SKUs contribute {share:.1%} of absolute error. The aggregate signed bias is {base.bias:.1%}. Week {int((week.error/week.actual).idxmax())} has the highest WAPE at {(week.error/week.actual).max():.1%}. These are descriptive findings on the incumbent."
report("WAPE_ERROR_DIAGNOSIS","Incumbent errors",diag)
limits="Four previously inspected quarters, 338 products. Confidence intervals resample whole launch Mondays and do not adjust for model selection. Nine incoming products have unseen material or colour. One calibration cohort supplies the trajectory distribution. Hidden evaluation and independent seasonal replication are unavailable."
report("RESEARCH_LIMITATIONS","Validation limits",limits)
report("FINAL_ACCURACY_ABLATION","Pooled comparison",overview(board.sort_values("wape").index)+"\nPer-period WAPE\n\n```text\n"+table(period)+"\n```")
best=board.wape.idxmin()
decision=f"Within the shared team screen, the lowest WAPE belongs to {best} ({board.loc[best,'wape']:.2%}). The July 2024 ensemble selection chose equal parts CatBoost and LightGBM. This challenger gained {board.loc['inner_blend','gain_pp']:.2f} percentage points pooled, with weaker results in both 2026 windows. Recommend an independent prospective comparison before replacing the incumbent."
report("REVISED_ARCHITECTURE_RECOMMENDATION","Recommendation",decision+"\n\nShared validation path: product attributes and calendar → log CatBoost and LightGBM → equal blend in units → X3 trajectories → weekly quantiles and total demand → X9 purchase decision. The original CatBoost remains the deployment reference pending approval. See [verification and limits](ACCURACY_PHASE_DECISION.md).")
report("ACCURACY_IMPROVEMENT_MASTER_REPORT","Rolling accuracy study",decision+"\n\n[Verification, buyer outputs and frozen comparison](ACCURACY_PHASE_DECISION.md)\n\n"+diag+"\n\n"+limits+overview(board.sort_values("wape").index))
fig,ax=plt.subplots(1,2,figsize=(12,5))
board.wape.sort_values().plot.bar(ax=ax[0],fontsize=7,title="Rolling national demand WAPE")
ax[1].plot(np.arange(1,len(by)+1)/len(by),by.cumsum()/by.sum())
ax[1].set(xlabel="Fraction of products, highest error first",ylabel="Fraction of absolute error",title="Error concentration")
fig.tight_layout()
fig.savefig(out/"accuracy.png",dpi=150)
book=nb.v4.new_notebook()
book.cells=[nb.v4.new_markdown_cell("# Rolling accuracy screen\nCan aligned objectives, historical comparables or alternative boosting improve calibrated WAPE? Features are limited to pre-launch inputs and matured historical outcomes. See the frozen protocol and executable manifest. Four exposed rolling quarters are evaluated with the official scorer."),nb.v4.new_code_cell("from pathlib import Path\nimport pandas as pd\nfrom IPython.display import Image, display\nout = Path('outputs/accuracy')\ndisplay(pd.read_csv(out/'comparison.csv'))\ndisplay(Image(filename=str(out/'accuracy.png')))"),nb.v4.new_markdown_cell(diag+"\n\n"+decision)]
from nbclient import NotebookClient
import sys
client=NotebookClient(book,resources={"metadata":{"path":"research"}},kernel_name="python3")
client.create_kernel_manager()
client.km.kernel_spec.argv[0]=sys.executable
client.execute()
nb.write(book,"research/22_accuracy_screen.ipynb")





