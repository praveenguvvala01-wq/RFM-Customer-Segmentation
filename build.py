import sqlite3, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font
from pathlib import Path
P=str(Path(__file__).resolve().parent)+"/"
con=sqlite3.connect(":memory:")
pd.read_csv(P+"data/online_retail.csv",dtype=str,keep_default_na=False).to_sql("sales",con,index=False)
parts=open(P+"queries.sql").read().split("\n-- "); parts[1:]=[x.split("\n",1)[1] for x in parts[1:]]
con.executescript(parts[0])
summary=pd.read_sql(parts[1],con); risk=pd.read_sql(parts[2],con); rfm=pd.read_sql("SELECT * FROM rfm",con)
for n,d in [("segment_summary",summary),("top_at_risk",risk),("customer_scores",rfm)]:
    d.to_csv(P+f"results/{n}.csv",index=False)
    if n=="customer_scores": continue
    print(d.to_string(index=False))
    fig,ax=plt.subplots(figsize=(10,0.35*(len(d)+1)+0.6)); ax.axis("off"); ax.set_title(n.replace("_"," ").capitalize(),fontweight="bold")
    t=ax.table(cellText=d.astype(str).values,colLabels=d.columns,loc="center",cellLoc="center"); t.scale(1,1.3)
    plt.savefig(P+f"images/{n}.png",dpi=120,bbox_inches="tight"); plt.close()
print(len(rfm), rfm.monetary.sum())
wb=Workbook(); dash=wb.active; dash.title="Dashboard"; s=wb.create_sheet("Summary"); c=wb.create_sheet("Customers")
c.append(list(rfm.columns))
for row in rfm.itertuples(index=False): c.append(list(row))
c.freeze_panes="A2"; c.auto_filter.ref=c.dimensions; n=len(rfm)+1
ci={k:chr(65+i) for i,k in enumerate(rfm.columns)}
seg=f"Customers!${ci['segment']}$2:${ci['segment']}${n}"; mon=f"Customers!${ci['monetary']}$2:${ci['monetary']}${n}"
s.append(["Segment","Customers","Revenue","Customer share","Revenue share"])
last=len(summary)+1
for i,name in enumerate(summary.segment,2):
    s.append([name,f"=COUNTIF({seg},A{i})",f"=SUMIF({seg},A{i},{mon})",f"=B{i}/SUM($B$2:$B${last})",f"=C{i}/SUM($C$2:$C${last})"])
    s[f"C{i}"].number_format="#,##0"; s[f"D{i}"].number_format=s[f"E{i}"].number_format="0.0%"
for x in s[1]: x.font=Font(name="Arial",bold=True)
for k,w in zip("ABCDE",[22,13,15,17,17]): s.column_dimensions[k].width=w
for k in "ABCDEFGH": c.column_dimensions[k].width=17
dash["A1"]="Customer Segmentation (RFM) Dashboard"; dash["A1"].font=Font(name="Arial",size=18,bold=True)
for k,label,f,fmt in [("A","Customers",f"=COUNTA({seg})","#,##0"),("F","Revenue (GBP)",f"=SUM({mon})","#,##0")]:
    dash[k+"3"]=label; dash[k+"4"]=f; dash[k+"4"].number_format=fmt; dash[k+"4"].font=Font(name="Arial",size=16,bold=True)
    dash.column_dimensions[k].width=20
for col,title,pos in [(4,"Share of customers","A6"),(5,"Share of revenue","A23")]:
    ch=BarChart(); ch.type="bar"; ch.title=title; ch.add_data(Reference(s,min_col=col,min_row=1,max_row=last),titles_from_data=True)
    ch.set_categories(Reference(s,min_col=1,min_row=2,max_row=last)); ch.legend=None; ch.width=20; ch.height=8
    ch.roundedCorners=False; ch.title.overlay=False; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.x_axis.scaling.orientation="maxMin"
    ch.y_axis.number_format="0%"; ch.dataLabels=DataLabelList(); ch.dataLabels.showVal=True
    for a in("showSerName","showCatName","showLegendKey"): setattr(ch.dataLabels,a,False)
    ch.dataLabels.numFmt="0.0%"; dash.add_chart(ch,pos)
dash.sheet_view.showGridLines=False; dash.sheet_properties.pageSetUpPr.fitToPage=True; dash.print_area="A1:L39"
wb.save(P+"RFM_Dashboard.xlsx")
