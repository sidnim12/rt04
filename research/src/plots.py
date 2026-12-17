from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from IPython.display import display,Image
import pandas as pd
from .data import OUT

BLUE='#075fcd'
INK='#152c49'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.labelcolor':INK,'text.color':INK,'axes.titleweight':'bold','axes.titlelocation':'left',
    'axes.titlepad':14,'font.family':'DejaVu Sans','axes.prop_cycle':plt.cycler(color=[BLUE,INK,'#67adf7'])})

def chart(title,unit):
    fig,ax=plt.subplots(figsize=(8,3.8),layout='constrained')
    ax.set_title(title)
    ax.set_ylabel(unit)
    ax.grid(axis='y',color='#e2ebf6')
    ax.set_axisbelow(True)
    return ax

def show(ax,name):
    folder=OUT/'figures'
    folder.mkdir(exist_ok=True)
    file=folder/(name+'.png')
    if ax.get_legend_handles_labels()[0]:
        ax.legend(frameon=False,fontsize=9)
    ax.figure.savefig(file,dpi=130)
    plt.close(ax.figure)
    display(Image(filename=str(file),width=760))

def scores():
    return pd.read_csv('research/experiment_results.csv').query("split=='test'").set_index('model')
