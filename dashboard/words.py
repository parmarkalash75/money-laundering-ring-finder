"""Turns a flag's numbers into plain sentences. Only states facts taken from that account's own data."""
def money(x): return f"${x:,.0f}"
def plural(n,w): n=int(n);return f"{n:,} {w}{'' if n==1 else 's'}"
def sentences(f):
    x=f['facts'];g=lambda k:x.get(k,0) or 0;o=[]
    if g('new_in_ach')>0: o.append(f"Received up to {money(g('new_in_ach'))} by ACH from an account it had never dealt with before.")
    elif g('new_in_max')>0: o.append(f"Received up to {money(g('new_in_max'))} from an account it had never dealt with before.")
    if g('new_out_ach')>0: o.append(f"Sent up to {money(g('new_out_ach'))} by ACH to an account it had never paid before.")
    elif g('new_out_max')>0: o.append(f"Sent up to {money(g('new_out_max'))} to an account it had never paid before.")
    if g('fi_n')+g('fo_n')>2: o.append(f"Dealt with {plural(g('fi_n')+g('fo_n'),'first-time partner')} that day.")
    if g('partner_count')>0: o.append(f"{plural(g('partner_count'),'partner')} that day also looked suspicious.")
    if g('hi_n')+g('ho_n')>0: o.append(f"Had {plural(g('hi_n')+g('ho_n'),'suspicious payment')} on earlier days.")
    if len(f['members'])>1: o.append(f"Suspicious payments link it to {plural(len(f['members'])-1,'other account')}.")
    o.append("New to the data: this was its first active day." if g('h_days')==0 else f"Was active on {plural(g('h_days'),'earlier day')}.")
    return o
