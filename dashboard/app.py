import json,pathlib,polars as pl,streamlit as st
from words import sentences,money
D=pathlib.Path(__file__).parent/'data';st.set_page_config(page_title='Money Laundering Ring Finder',layout='wide')
@st.cache_data
def load(): return json.load(open(D/'flags.json')),pl.read_parquet(D/'case_payments.parquet'),json.load(open(D/'curves.json')),json.load(open(D/'final.json')),json.load(open(D/'final_ranges.json'))
F,E,C,R,W=load()
st.title('Money Laundering Ring Finder')
st.caption("Simulated data from IBM (github.com/IBM/AML-Data, CDLA-Sharing-1.0). Not real bank customers.")
page=st.sidebar.radio('Page',['Daily list','Case view','Team size','Results and limits'])
day=st.sidebar.selectbox('Day',[9,10],format_func=lambda d:f'{d} September 2022') if page!='Results and limits' else None
show=st.sidebar.toggle('Show the answer key',False,help='The simulation records which payments were laundering. A real bank would not have this.') if page in('Daily list','Case view') else False
T=[f for f in F if f['day']==day]
if page=='Daily list':
    st.subheader(f'Accounts to check first, {day} September')
    st.write('The 100 most suspicious accounts that day, most suspicious first. Accounts caught by the written rule are handled separately and are not in this list.')
    rows=[{'Rank':f['rank'],'Account':f['account'],'Accounts in case':len(f['members']),'Main reason':f['reasons'][0][0] if f['reasons'] else '','What happened':sentences(f)[0],**({'Laundering?':'Yes' if f['truth'] else 'No'} if show else {})} for f in T]
    st.dataframe(rows,hide_index=True,width='stretch',height=600)
elif page=='Case view':
    f=st.selectbox('Flagged account',T,format_func=lambda f:f"Rank {f['rank']}: account {f['account']}, {len(f['members'])} in case")
    a,b=st.columns([1,2])
    with a:
        st.subheader('Why it was flagged')
        for s in sentences(f): st.write('- '+s.replace('$','\\$'))
        st.caption('What pushed the score up most: '+', '.join(r[0].lower() for r in f['reasons'][:3])+'.')
        if show: st.info('Answer key: this account did touch laundering that day.' if f['truth'] else 'Answer key: this account did not touch laundering that day. This is a false alarm.')
    e=E.filter(pl.col('case')==f['case'])
    with b:
        st.subheader('The connected accounts')
        if e.height==0: st.write('No suspicious payments link this account to others.')
        else:
            g=e.group_by('fa','ta').agg(pl.col('usd').sum(),pl.len().alias('n'),pl.col('p').max(),pl.col('y').max()).sort('fa','ta');deg=max(pl.concat([g['fa'],g['ta']]).value_counts()['count']);dot=[f'digraph{{rankdir={"TB" if deg<=3 else "LR"};'+'bgcolor="transparent";node[shape=box,style="rounded,filled",fillcolor="#E8EEF7",color="#5B7DB1",fontname="Helvetica",fontsize=10];edge[color="#7A7A7A",fontname="Helvetica",fontsize=9];',f'"{f["account"]}"[fillcolor="#1F4E8C",fontcolor="white"];']
            for x in g.iter_rows(named=True): dot.append(f'"{x["fa"]}"->"{x["ta"]}"[label="{money(x["usd"])}{"" if x["n"]==1 else " in "+str(x["n"])}"{",color=\"#B3261E\",penwidth=2" if show and x["y"] else ""}];')
            st.graphviz_chart(''.join(dot)+'}',width='content' if deg<=3 else 'stretch');st.caption('Dark box: the flagged account. Arrows show who paid whom, in US dollars.'+(' Red arrows are laundering in the answer key.' if show else ''))
            st.dataframe(e.sort('ts').select(pl.col('ts').dt.strftime('%d %b %H:%M').alias('When'),pl.col('fa').alias('From'),pl.col('ta').alias('To'),pl.col('usd').round(2).alias('US dollars'),pl.col('fmt').alias('Type'),pl.when(pl.col('nw')==1).then(pl.lit('Yes')).otherwise(pl.lit('No')).alias('First between them')),hide_index=True,width='stretch')
elif page=='Team size':
    st.subheader('How many accounts should the team check each day?')
    K=C['k'];k=st.select_slider('Accounts checked per day',K,200);i=K.index(k);kind='harder' if st.toggle('Leave out the easy pattern',False) else 'main'
    tot=C[f'total_{kind}_{day}'];a,b,c=st.columns(3);x=C[f'case_focus_{kind}_{day}'][i];y=C[f'simple_{kind}_{day}'][i]
    a.metric('Laundering accounts found',f'{x:.0f} of {tot}');b.metric('Share of checks that were right',f'{x/k:.0%}');c.metric('Found without the network',f'{y:.0f}')
    st.line_chart(pl.DataFrame({'Accounts checked':K,'With network':[v/tot*100 for v in C[f'case_focus_{kind}_{day}']],'Without network':[v/tot*100 for v in C[f'simple_{kind}_{day}']]}),x='Accounts checked',y=['With network','Without network'],y_label='Laundering accounts found (%)')
    st.write('**What it costs.** These two numbers are assumptions. Change them to fit your team.')
    u,v=st.columns(2);cost=u.number_input('Cost of one check (Indian rupees)',1,100000,324);val=v.number_input('Value of finding one laundering account (Indian rupees)',1,10000000,2500)
    net=[C[f'case_focus_{kind}_{day}'][j]*val-K[j]*cost for j in range(len(K))];j=max(range(len(K)),key=net.__getitem__);st.write(f'With these assumptions, the best list size on this day is about **{K[j]:,} accounts**, and checking {k:,} is worth ₹{net[i]:,.0f} after costs. The starting values match the cost workbook in the milestone7 folder.')
else:
    st.subheader('Final test: 9 and 10 September 2022, scored once')
    M=lambda v,n,q='top100':R[v][n][q];n=[('busiest accounts','Busiest accounts first'),('simple','Model without the network'),('network','First network model'),('case_focus','Final network model')]
    st.table([{'Method':t,'Right in top 100':f"{M(v,'main'):.0f}",'Without the easy pattern':f"{M(v,'harder'):.0f}",'Also without giant accounts':f"{M(v,'hardest'):.0f}",'Checks to catch 80%':f"{M(v,'main','checks80'):,.0f}"} for v,t in n])
    r=W['harder']['top100_final'];st.write(f"95% range for the final model without the easy pattern: {r[0]:.0f} to {min(r[1],100):.0f}. From one flagged account, a case recovers {R['cases']['recovered']:.0%} of the other known ring members, with {R['cases']['wrong_per_case']:.1f} wrongly included accounts per case.")
    st.markdown("""**Read these before using the numbers**
- The near-perfect first column comes from an easy pattern in the simulation: a first-time ACH payment of \\$5,000 to \\$20,000. The second column leaves it out.
- About 15 giant accounts a day pay so many others that they nearly always touch some laundering. The third column leaves them out too.
- The saving in checks depends on the day: 76% on 9 September and 32% on 10 September.
- This is one simulated world and two days. Real banks will behave differently.""")
