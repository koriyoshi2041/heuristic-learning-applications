"""Post-failure audit only. Input values are read manually from Perera et al. figures 4 and 5."""
from formula import *
# pdftoppm -f 6 -l 6 -singlefile -scale-to 4500 -x 1550 -y 1400 -W 800 -H 980 -png perera.pdf crack5
# x in crop pixels. x_top6 = first crossing at 1/6 depth from top; x_mid = midheight.
# Upper/lower y-pixels: 101,213; 437,547; 778,885.
t=pd.DataFrame([['NSC-III',212,633,424,542,76.5,76.5],['HSC-III',211,634,452,520,85,85],['HSC-VI',210,630,410,480,75,105.5]],columns='id x_support x_load x_mid x_top6 Vcr Vu'.split())
t['projection_per_a']=(t.x_top6-t.x_mid)/(t.x_load-t.x_support)
t['distance_to_load_per_a']=(t.x_load-t.x_top6)/(t.x_load-t.x_support)
t['ratio']=t.Vu/t.Vcr
print(t.round(3).to_string(index=False))
t.to_csv(path/'fig5_diagnostic.csv',index=False)
# pdftoppm -f 5 -l 5 -singlefile -png -scale-to 1600 -x 580 -y 780 -W 500 -H 700 perera.pdf load4
# figure axes origin 64,282. 14mm at x398. 200kN at y75.
t2=pd.DataFrame([['NSC-III',188,123,204,215],['HSC-VI',172,127,180,153]],columns='id x_cr y_cr x_after y_after'.split())
for stage in ['cr','after']:
    t2['mm_'+stage]=(t2['x_'+stage]-64)*14/(398-64)
    t2['kN_'+stage]=(282-t2['y_'+stage])*200/(282-75)
t2['remaining_fraction']=t2.kN_after/t2.kN_cr
print(t2.round(3).to_string(index=False))
t2.to_csv(path/'fig4_drop.csv',index=False)
