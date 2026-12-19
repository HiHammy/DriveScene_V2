from pathlib import Path
p=Path('/home/michael/DriveScene-phase7/src/v2/append_phase6_scaling_guide.py')
s=p.read_text()
s=s.replace("['T05','T06','S6-04']","['T05','T06']")
s=s.replace("('Grouped cross-validation','MODEL AND VALIDATION'","('Development learning curve','MODEL AND VALIDATION',['S6-04'],['Both metrics decline as training data grow, under an unchanged development split and fixed estimator architecture. The plot is measured, not a hypothetical scaling law. The source CSV retains the full precision and the corresponding training subsets.']),\n('Grouped cross-validation','MODEL AND VALIDATION'")
s=s.replace("['S6-11','E03','T12']","['S6-11','E03']")
s=s.replace("('Representative camera cases','ACTUAL CAMERA EVIDENCE'","('Frozen acceptance criteria','CONFIRMATION',['T12'],['All six predeclared point criteria pass on the fresh confirmation cohort. The moving-actor maximum retains at least half the CV Kalman benefit over the stationary baseline; the stationary maximum limits unwanted velocity on stationary actors. Relative improvements against the frozen original HGB exceed five percent. The gate results apply to the reference-supported cohort, not all detected or missing actors.']),\n('Representative camera cases','ACTUAL CAMERA EVIDENCE'")
p.write_text(s)
