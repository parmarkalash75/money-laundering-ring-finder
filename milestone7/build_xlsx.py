"""Milestone 7 cost model as a workbook with live formulas. Detection numbers are measured; money inputs are assumptions."""
import json,numpy as np
from openpyxl import Workbook
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.chart import ScatterChart,Reference,Series
X=json.load(open('curves7.json'));K=X['k'];F1=X['final test 1'];av=lambda v:np.mean([F1[f'{v}|main|{d}']['found'] for d in(9,10)],0).round(2).tolist()
Z=json.load(open('size.json'));wb=Workbook();A='Arial'
blue=Font(name=A,color='0000FF');bold=Font(name=A,bold=True);norm=Font(name=A);green=Font(name=A,color='008000');yel=PatternFill('solid',fgColor='FFFF00');hd=PatternFill('solid',fgColor='D9E1F2')
def put(ws,c,v,f=norm,nf=None,fill=None,wrap=False):
    x=ws[c];x.value=v;x.font=f
    if nf:x.number_format=nf
    if fill:x.fill=fill
    if wrap:x.alignment=Alignment(wrap_text=True,vertical='top')
def head(ws,r,L):
    for i,t in enumerate(L): put(ws,f'{chr(65+i)}{r}',t,bold,fill=hd,wrap=True)
r=wb.active;r.title='Read me';r.column_dimensions['A'].width=110
for i,t in enumerate(['Team size and cost model: Money Laundering Ring Finder','What is measured: every "found" number. They come from final test 1 (9 and 10 September, simulated data), averaged over 2 days and 5 random training samples.','What is assumed: every number about money and time, on the Assumptions sheet. No bank supplied them.','How to use it: change the yellow cells on the Assumptions sheet. Every other sheet recalculates.','Example: if a check takes your team 30 minutes, put 30 in Assumptions B7.','A check means one investigator reviewing one account for one day.','The list size of 300 is where extra checks stop paying quickly, on the practice days (7 and 8 September) and on final test 1. It was chosen after the test results were known, so treat it as a starting point.','Colours: blue = typed input, black = formula, green = taken from another sheet, yellow = you may change it.','Data: IBM Transactions for Anti Money Laundering, CDLA-Sharing-1.0, https://github.com/IBM/AML-Data'],1): put(r,f'A{i}',t,bold if i==1 else norm,wrap=True)
a=wb.create_sheet('Assumptions');[a.column_dimensions.__getitem__(c).__setattr__('width',w) for c,w in(('A',46),('B',16),('C',80))]
head(a,1,['Input','Value','Where it comes from'])
P=[('Investigator pay per year (INR)',461307,'#,##0','PayScale average for an Anti-Money Laundering Analyst in India, 2025. https://payscale.com/research/IN/Job=Anti-Money_Laundering_Analyst/Salary'),
('Overhead multiplier on pay',1.5,'0.0"x"','ASSUMED. Covers office, software, managers and benefits.'),
('Working hours per person per year',1600,'#,##0','ASSUMED. After holidays, leave, training and breaks.'),
('Days per year that need checking',365,'#,##0','ASSUMED. Payments arrive every day.'),
('Spare',None,None,None),
('Minutes per check',45,'#,##0','ASSUMED. One vendor blog puts a first look at 5 to 10 minutes and a deep review at 2 to 8 hours, without a source. https://www.sanctionscanner.com/blog/aml-alert-investigation-workflow-from-alert-to-sar-decision-1376'),
('Value of one laundering account found (INR)',2500,'#,##0','ASSUMED, and the weakest input. See the Break-even sheet, which does not need it.'),
('Accounts checked from the ranked list per day',300,'#,##0','DECISION. Pick a size from the Detection sheet.')]
P[4]=('Written-rule flags per day',169.5,'#,##0.0','MEASURED, final test 1: 339 flags over 2 days. Always checked first.')
for i,(n,v,nf,s) in enumerate(P,2):
    put(a,f'A{i}',n);put(a,f'B{i}',v,blue,nf,None if 'MEASURED' in s else yel);put(a,f'C{i}',s,wrap=True)
put(a,'A10','Laundering accounts found by the rule per day');put(a,'B10',153.5,blue,'#,##0.0');put(a,'C10','MEASURED, final test 1: 307 of the 339 flags.')
put(a,'A11','Cost of one check (INR)',bold);put(a,'B11','=B2*B3/B4*B7/60',bold,'#,##0');put(a,'C11','Pay x overhead / hours x time per check')
# rows: 2 pay,3 mult,4 hours,5 days,6 rule flags,7 minutes,8 value,9 list size
d=wb.create_sheet('Detection');d.column_dimensions['A'].width=18
head(d,1,['Checks per day','Found: final model','Found: first network model','Found: no network','Extra checks','Extra found','Share of the extra checks that are right','Checks per extra find','Cost of the extra finds, each (INR)','Net value per day at the assumed value (INR)'])
C=[av(v) for v in('case_focus','network','simple')]
for i,k in enumerate(K,2):
    put(d,f'A{i}',k,blue,'#,##0')
    for c,z in zip('BCD',C): put(d,f'{c}{i}',z[i-2],blue,'#,##0.0')
    put(d,f'E{i}',f'=A{i}-A{i-1}' if i>2 else '=A2',norm,'#,##0');put(d,f'F{i}',f'=B{i}-B{i-1}' if i>2 else '=B2',norm,'#,##0.0')
    put(d,f'G{i}',f'=F{i}/E{i}',norm,'0.0%');put(d,f'H{i}',f'=IF(F{i}>0,E{i}/F{i},0)',norm,'#,##0.0');put(d,f'I{i}',f'=H{i}*Assumptions!$B$11',green,'#,##0');put(d,f'J{i}',f'=B{i}*Assumptions!$B$8-A{i}*Assumptions!$B$11',green,'#,##0;(#,##0);-')
n=len(K)+1;put(d,f'A{n+2}',f'Laundering accounts per day not caught by the rule: 596 (MEASURED). Found numbers exclude the rule.')
for c in 'BCDEFGHIJ': d.column_dimensions[c].width=17
ch=ScatterChart();ch.title='Laundering accounts found as the list grows';ch.x_axis.title='Checks per day';ch.y_axis.title='Found per day';ch.x_axis.scaling.max=2000;ch.x_axis.scaling.min=0;ch.y_axis.scaling.min=0;ch.height=9;ch.width=20
for c in(2,3,4):
    s=Series(Reference(d,min_col=c,min_row=1,max_row=n),Reference(d,min_col=1,min_row=2,max_row=n),title_from_data=True);s.marker.symbol='none';s.smooth=False;ch.series.append(s)
ch.roundedCorners=False;ch.legend.overlay=False;ch.title.overlay=False;ch.x_axis.title.overlay=False;ch.y_axis.title.overlay=False;ch.x_axis.delete=False;ch.y_axis.delete=False;ch.legend.position='b';d.add_chart(ch,f'A{n+4}')
t=wb.create_sheet('Team and cost');t.column_dimensions['A'].width=46
for c in 'BCDE': t.column_dimensions[c].width=22
head(t,1,['Per day unless stated','Final model','First network model','No network','Busiest accounts first'])
put(t,'A2','Ranked checks for the same detection');put(t,'B2','=Assumptions!B9',green,'#,##0')
for c,k in(('C','same_net1'),('D','same_none'),('E','same_busy')): put(t,f'{c}2',Z[k]['value'],blue,'#,##0')
rows=[('Written-rule checks',lambda c:'=Assumptions!$B$6','#,##0.0'),('All checks',lambda c:f'={c}2+{c}3','#,##0'),('People needed',lambda c:f'={c}4*Assumptions!$B$7/60*Assumptions!$B$5/Assumptions!$B$4','#,##0'),('Cost per year (INR)',lambda c:f'={c}4*Assumptions!$B$11*Assumptions!$B$5','#,##0'),('Saved by the final model',lambda c:f'=1-$B$6/{c}6','0.0%;(0.0%);-')]
for i,(nm,f,nf) in enumerate(rows,3):
    put(t,f'A{i}',nm)
    for c in 'BCDE': put(t,f'{c}{i}',f(c),green if i==3 else norm,nf)
put(t,'A9','MEASURED: checks each method needs to match what the final model finds with 300 (250 accounts a day). These stay fixed, so columns C to E are only comparable while the list size is 300.',wrap=True)
put(t,'A11','Found per day, ranked list');put(t,'B11','=INDEX(Detection!B2:B24,MATCH(Assumptions!B9,Detection!A2:A24,1))',green,'#,##0.0')
put(t,'A12','Found per day, with the rule');put(t,'B12','=B11+Assumptions!B10',norm,'#,##0.0');put(t,'A13','All laundering accounts per day');put(t,'B13',749.5,blue,'#,##0.0');put(t,'A14','Share found');put(t,'B14','=B12/B13',norm,'0.0%');put(t,'A15','Share of all checks that are right');put(t,'B15','=B12/B4',norm,'0.0%')
b=wb.create_sheet('Break-even');b.column_dimensions['A'].width=34
head(b,1,['Best list size, by check time and value','Value INR 1,000','Value INR 5,000','Value INR 20,000','Cost per check (INR)'])
for i,v in enumerate((1000,5000,20000)): put(b,f'{"BCD"[i]}2',v,blue,'#,##0',yel)
put(b,'A2','Value of one account found (INR)')
h=wb.create_sheet('Workings')
for q,m in enumerate((20,45,120)):
    rr=3+q;put(b,f'A{rr}',m,blue,'0" minutes per check"',yel);put(b,f'E{rr}',f'=Assumptions!$B$2*Assumptions!$B$3/Assumptions!$B$4*A{rr}/60',green,'#,##0')
    for i,c in enumerate('BCD'):
        col=chr(66+q*3+i);put(h,f'{col}1',f"='Break-even'!A{rr}&\" min, value \"&'Break-even'!{c}2",bold)
        for j in range(2,len(K)+2): put(h,f'{col}{j}',f"=Detection!$B{j}*'Break-even'!{c}$2-Detection!$A{j}*'Break-even'!$E{rr}",green,'#,##0;(#,##0);-')
        put(b,f'{c}{rr}',f'=IF(MAX(Workings!{col}2:{col}{n})<=0,0,INDEX(Detection!$A$2:$A${n},MATCH(MAX(Workings!{col}2:{col}{n}),Workings!{col}2:{col}{n},0)))',green,'#,##0;(#,##0);"none"')
put(h,'A1','Net value per day',bold)
for j in range(2,len(K)+2): put(h,f'A{j}',f'=Detection!A{j}',green,'#,##0')
put(b,'A8','Growing the list from 300 to 500',bold);put(b,'A9','Checks per extra account found');put(b,'B9','=(500-300)/(INDEX(Detection!B2:B24,MATCH(500,Detection!A2:A24,0))-INDEX(Detection!B2:B24,MATCH(300,Detection!A2:A24,0)))',green,'#,##0.0');put(b,'A10','Worth it if one find is worth more than (INR)');put(b,'B10','=B9*Assumptions!B11',green,'#,##0')
for ws in wb: ws.sheet_view.showGridLines=False
for ws in(a,d,t,b): ws.freeze_panes='A2'
for c in 'BCDE': b.column_dimensions[c].width=20
for c in 'ABCDEFGHIJ': h.column_dimensions[c].width=24
for ws in wb: ws.page_setup.orientation='landscape';ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
b.column_dimensions['A'].width=46;wb.save('cost_model.xlsx')
