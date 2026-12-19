"""Fresh cohort transfer of the frozen tracking, motion and uncertainty stack."""
import sys
from phase9_X_adapt import X,COLLECTION,read,dump,check
import phase9_D_transfer as D
import phase9_EFG_transfer as E
def main():
 check();variant,action=sys.argv[1:3];assert variant in ('original','adapted')
 B=X/variant;D.BASE=B;D.DATA=COLLECTION;D.P=B/'9C';D.OUT=B/'9D'
 E.BASE=B;E.DATA=COLLECTION;E.P=B/'9C';E.O=B/'9E';E.F=B/'9F';E.G=B/'9G'
 if action=='tracking_predict':D.predicts('holdout')
 elif action=='tracking_score':D.evaluate_split('holdout')
 elif action=='motion_predict':E.predict('holdout')
 elif action=='motion_score':E.score('holdout')
 else:raise ValueError(action)
if __name__=='__main__':main()
