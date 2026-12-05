"""SCIENTIA — exact visual summaries of existing educational test data.

No synthetic measurement is introduced here. No interpolation, hidden missing
values or decorative geometry in the data field. Every chart has a data table.
"""
from html import escape
from math import isfinite

def h(v):
    return escape(str(v),quote=True)

def table(l,headers,rows):
    return '<div class="scientia-table-wrap"><table class="scientia-table"><thead><tr>'+''.join(f'<th scope="col">{h(x)}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<{"th scope=row" if i==0 else "td"}>{h(x)}</{"th" if i==0 else "td"}>' for i,x in enumerate(row))+'</tr>' for row in rows)+'</tbody></table></div>'

def bars(l,labels,values,title,xlabel,ylabel):
    assert len(labels)==len(values) and 0<len(values)<=12
    assert all(isinstance(v,(int,float)) and isfinite(v) and v>=0 for v in values)
    top=max(max(values),1)
    left,right,baseline,high=52,470,192,25
    span=(right-left)/len(values)
    a=[f'<svg class="scientia-plot" viewBox="0 0 500 245" role="img" aria-label="{h(title)}">',
       '<g class="scientia-gridlines">']
    for i in range(5):
        val=top*i/4
        y=baseline-(baseline-high)*i/4
        a.append(f'<path d="M{left} {y:.2f}H{right}"/>')
    a+=['</g><g class="scientia-tick">']
    for i in range(5):
        val=top*i/4
        y=baseline-(baseline-high)*i/4
        a.append(f'<text x="44" y="{y+4:.2f}" text-anchor="end">{val:g}</text>')
    a+=['</g><g class="scientia-bars">']
    for i,(label,v) in enumerate(zip(labels,values)):
        x=left+(i+.5)*span
        height=(baseline-high)*v/top
        a.append(f'<rect x="{x-span*.28:.2f}" y="{baseline-height:.2f}" width="{span*.56:.2f}" height="{height:.2f}"/>')
        a.append(f'<text x="{x:.2f}" y="{baseline-height-6:.2f}" text-anchor="middle">{h(v)}</text>')
        a.append(f'<text x="{x:.2f}" y="208" text-anchor="middle">{h(label)}</text>')
    a+=['</g><path class="scientia-axis" d="M52 25V192H470"/>',
        f'<text class="scientia-axis-label" x="260" y="235" text-anchor="middle">{h(xlabel)}</text>',
        f'<text class="scientia-axis-label" x="52" y="13">{h(ylabel)}</text></svg>']
    return '<figure class="scientia-figure"><figcaption>'+h(title)+'</figcaption>'+''.join(a)+table(l,[xlabel,ylabel],zip(labels,values))+'</figure>'

def render(l,c):
    fr=l=="fr"
    cid=c["id"]
    result=""
    if cid=="LF-LAB-011":
        o=c["observed"]
        result=bars(l,o["years"],o["counts"],"Distribution des dates renseignées" if fr else "Distribution of available dates","Année" if fr else "Year","Effectif" if fr else "Count")
        result+=f'<p class="scientia-note">{"Dates manquantes" if fr else "Missing dates"} : {h(o["missing"])}</p>'
    elif cid=="LF-LAB-013":
        o=c["observed"]
        result=bars(l,list(range(len(o))),o,"Modules de la DFT (valeurs arrondies du rapport)" if fr else "DFT magnitudes (rounded report values)","Indice k" if fr else "Index k","Module" if fr else "Magnitude")
    elif cid=="LF-LAB-012":
        nodes=c["inputs"]["nodes"]
        matrix=c["observed"]["matrix"]
        assert len(matrix)==len(nodes) and all(len(row)==len(nodes) for row in matrix)
        result='<figure class="scientia-figure"><figcaption>'+("Matrice d’adjacence : ligne source, colonne destination" if fr else "Adjacency matrix: source row, destination column")+'</figcaption>'+table(l,["i → j",*nodes],[(n,*row) for n,row in zip(nodes,matrix)])+'</figure>'
    elif cid=="LF-LAB-016":
        vals=c["inputs"]
        result='<figure class="scientia-figure"><figcaption>'+("Humidité relative : série fictive, valeur manquante conservée" if fr else "Relative humidity: synthetic series, missing value retained")+'</figcaption>'+table(l,["Indice" if fr else "Index","HR (%)" if fr else "RH (%)"],[(i+1,v if v is not None else ("Non renseigné" if fr else "Missing")) for i,v in enumerate(vals)])+'</figure>'
    if not result:
        return ""
    note="Visualisation pédagogique des données du rapport, pas une mesure physique." if fr else "Educational visualization of report data, not a physical measurement."
    return '<div class="scientia-evidence"><p class="scientia-note">'+h(note)+'</p>'+result+'</div>'

def selftest():
    test={"id":"LF-LAB-011","observed":{"years":[2020,2021],"counts":[0,3],"missing":1}}
    out=render("en",test)
    assert 'Missing dates : 1' in out and '>0<' in out and '>3<' in out
    out=render("fr",{"id":"LF-LAB-016","inputs":[0,None,2]})
    assert "Non renseigné" in out and ">0<" in out
    assert render("en",{"id":"LF-LAB-001"})==""
    print("PASS: SCIENTIA zero values, missing data and explicit educational scope.")
