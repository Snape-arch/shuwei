from pathlib import Path
p=Path(__file__).with_name('plot_round.py')
s=p.read_text(encoding='utf-8').replace(';a.invert_yaxis()','')
s=s.replace('axes[0].set_yticks(np.arange(len(order)),[LABEL[k] for k in order]);','axes[0].invert_yaxis();axes[0].set_yticks(np.arange(len(order)),[LABEL[k] for k in order]);')
s=s.replace('xytext=(4,4)',"xytext=((4,-12) if method=='rolling64' else (4,6))")
p.with_name('plot_final.py').write_text(s,encoding='utf-8')
print('final plotting copy prepared; frozen research source retained')
