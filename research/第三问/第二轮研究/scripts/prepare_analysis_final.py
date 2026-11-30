from pathlib import Path
p=Path(__file__).with_name('analyze_round.py')
s=p.read_text(encoding='utf-8').replace("old=pd.read_csv(OUT/'matched_trials_validation.csv');new=", "old=pd.concat([pd.read_csv(OUT/'matched_trials_validation.csv'),pd.read_csv(OUT/'scheduling_trials_validation.csv')],ignore_index=True);new=")
p.with_name('analyze_final.py').write_text(s,encoding='utf-8')
print('final analysis reads original and supplementary first-round comparators; frozen source retained')
