"""Independent evaluated alternative visualizations for the course submission.

Run: python alternatives.py
Writes two standalone HTML files using the actual bundled synthetic dataset.
They are NOT the selected attack-path investigation UI.
"""
from pathlib import Path
from collections import defaultdict, Counter, deque
import math
import plotly.graph_objects as go
from data_engine import load_data, candidates, structural_indicators
from visual_modes import containment_graph

HERE=Path(__file__).resolve().parent

def parallel_coordinates(data):
    users,targets=candidates(data)
    rows=structural_indicators(data,[u for u,_ in users],[t for t,_ in targets])
    rows=sorted(rows,key=lambda r:(-r['targets'],r['shortest'] or 999,-r['direct_out']))
    # Labeled and reproducible sampling: high, partial and zero-reachability accounts.
    groups={"high":[r for r in rows if r['targets']>1][:20],
            "partial":[r for r in rows if r['targets']==1][:12],
            "none":[r for r in rows if r['targets']==0][:12]}
    chosen=sum(groups.values(),[])
    if not chosen:return go.Figure()
    dims=[dict(label='Reachable high-value targets',values=[r['targets'] for r in chosen]),
          dict(label='Shortest hops (0 = none)',values=[r['shortest'] or 0 for r in chosen]),
          dict(label='Log1p outgoing pairs',values=[math.log1p(r['direct_out']) for r in chosen])]
    fig=go.Figure(go.Parcoords(dimensions=dims,line=dict(color=[r['targets'] for r in chosen],colorscale=[[0,'#e9dfce'],[.5,'#89a993'],[1,'#426e5e']],showscale=True,colorbar=dict(title='Targets'))))
    fig.update_layout(title='Alternative A · Parallel coordinates — synthetic identity graph',
                      annotations=[dict(text='Each line represents an account; selected sample contains high, partial and zero-reachability cases.',xref='paper',yref='paper',x=0,y=-.12,showarrow=False,font=dict(size=12))],
                      margin=dict(l=85,r=100,t=95,b=100),paper_bgcolor='#fffdfa',font=dict(family='Arial',color='#293b33'))
    return fig

def sunburst(data, zip_path, max_children_per_parent=18, max_depth=4):
    """Based exclusively on explicit ContainedBy records, never permission edges."""
    org=containment_graph(zip_path,data['objects']);objs=data['objects']
    roots=sorted([i for i,v in objs.items() if v['type']=='Domain'],key=lambda n:objs[n]['name'])
    labels=['Directory'];parents=[''];ids=['root'];values=[0];colors=['Root'];
    q=deque((root,'root',1) for root in roots);seen=set()
    while q:
        node,parent,depth=q.popleft()
        if node in seen or depth>max_depth:continue
        seen.add(node)
        oid='item_'+str(len(ids));ob=objs[node]
        ids.append(oid); labels.append(ob['name'].split('@')[0][:31]);parents.append(parent);values.append(1);colors.append(ob['type'])
        children=sorted(org.successors(node),key=lambda k:objs.get(k,{}).get('name',k)) if node in org else []
        for child in children[:max_children_per_parent]:q.append((child,oid,depth+1))
    # branchvalues total: counts each displayed node as 1, including parents.
    fig=go.Figure(go.Sunburst(ids=ids,labels=labels,parents=parents,values=values,branchvalues='remainder',
                              marker=dict(colors=[{'Domain':'#aa7045','Ou':'#68957c','Container':'#a7b7a5','User':'#537d93','Group':'#81657d','Computer':'#4b8370'}.get(k,'#d2d7cd') for k in colors]),
                              hovertemplate='%{label}<br>Count contribution: %{value}<extra></extra>',maxdepth=4))
    fig.update_layout(title='Alternative B · Sunburst — actual directory containment',
                      annotations=[dict(text='Hierarchy from ContainedBy (not attack-path permissions). Top 18 children/parent, up to four levels.',
                                        x=.5,y=-.04,xref='paper',yref='paper',showarrow=False,font=dict(size=12))],
                      height=800,margin=dict(l=25,r=25,t=80,b=65),paper_bgcolor='white',font=dict(family='Arial'))
    return fig

def main():
    source=HERE/'ad_sampledata.zip';data=load_data(source)
    out=HERE/'alternative_outputs';out.mkdir(exist_ok=True)
    a=parallel_coordinates(data);b=sunburst(data,source)
    a.write_html(out/'parallel_coordinates.html',include_plotlyjs=True,full_html=True)
    b.write_html(out/'sunburst.html',include_plotlyjs=True,full_html=True)
    print('Generated:',out/'parallel_coordinates.html',out/'sunburst.html')

if __name__=='__main__':main()
