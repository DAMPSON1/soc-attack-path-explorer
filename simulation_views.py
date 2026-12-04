"""Before/after graph comparison for exploratory relationship-record removal.
This visual shows modeled directed reachability, not verified exploitation.
"""
import collections
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data_engine import analyze, graph_after_removal, TRAVERSABLE



# Descriptions are qualitative permission capabilities, not a risk rating.
PERMISSION_CAPABILITIES = {
    'WriteDacl':'change access permissions',
    'WriteOwner':'change object ownership',
    'Owns':'control ownership-related permissions',
    'GenericAll':'broad object control',
    'GenericWrite':'modify object properties',
    'AddMember':'add group members',
    'MemberOf':'retain group membership',
    'ForceChangePassword':'reset a user password',
    'AllExtendedRights':'use extended object rights',
    'GetChangesAll':'replication-related rights',
    'DCSync':'replication-related rights',
    'AdminTo':'administrative access to a computer',
    'AllowedToAct':'resource-based delegation rights',
    'AddKeyCredentialLink':'modify key credentials',
}

# Indicators describe surviving modeled capabilities, not a numeric risk level.
SENSITIVE_RIGHTS = {
    'GenericAll','WriteDacl','WriteOwner','Owns','AddMember',
    'ForceChangePassword','AllExtendedRights','DCSync','GetChangesAll',
    'AllowedToAct','AddKeyCredentialLink','AdminTo'
}

def residual_indicator(excluded, remaining):
    kinds={r['relation'] for r in remaining}
    if not remaining:
        return 'Connection removed'
    if 'GenericAll' in kinds:
        return 'Broad control remains'
    if excluded['relation'] in kinds:
        return 'Same permission remains'
    if kinds & SENSITIVE_RIGHTS:
        return 'Powerful rights remain'
    return 'Other access remains'

def permission_impact_summary(excluded, remaining):
    """Brief factual capability assessment; not a security-risk score."""
    kind=excluded.get('relation','Unknown')
    action=PERMISSION_CAPABILITIES.get(kind,'a relationship capability')
    remaining_kinds={r.get('relation') for r in remaining}
    if not remaining:
        return f"{kind} ({action}) excluded; this modeled connection is no longer supported."
    if 'GenericAll' in remaining_kinds:
        return f"{kind} ({action}) excluded; GenericAll still grants broad object control. Exposure persists."
    if kind=='WriteDacl' and ('Owns' in remaining_kinds or 'WriteOwner' in remaining_kinds):
        return 'ACL editing record excluded; ownership-related rights remain. Exposure persists.'
    if kind in remaining_kinds:
        return f"{kind} ({action}) still exists through another record. Capability remains."
    if remaining_kinds=={'MemberOf'}:
        return f"{kind} ({action}) excluded; group membership remains. Its privileges need review."
    return f"{kind} ({action}) excluded; other rights remain. Risk reduction is not established."

def path_delta(data, sources, target, removed=None):
    """Summarize path reachability and alternatives for selected starting accounts."""
    sources=list(dict.fromkeys(sources or []))[:5]
    original=data['graph']
    modified=graph_after_removal(data,removed)
    rows=[]
    for src in sources:
        if not target or src not in original or target not in original:
            continue
        before=nx.has_path(original,src,target)
        after=nx.has_path(modified,src,target)
        original_route=nx.shortest_path(original,src,target) if before else None
        surviving_route=nx.shortest_path(modified,src,target) if after else None
        old_hops=len(original_route)-1 if original_route else None
        new_hops=len(surviving_route)-1 if surviving_route else None
        rows.append({'source':src,'before':before,'after':after,'before_hops':old_hops,'after_hops':new_hops,
                     'interrupted':before and not after,
                     'rerouted':before and after and original_route!=surviving_route})
    return rows


def _paths(data,sources,target,removed):
    try:
        return analyze(data,sources,target,removed,max_paths=3) if target else {}
    except (nx.NetworkXError, nx.NetworkXNoPath, nx.NodeNotFound):
        return {}


def comparison_figure(data,sources,target,removed=None,focus=None):
    """Graphically compare actual displayed paths before and after an optional removal.

    Both halves share an identical node placement so changes are visible without
    being confounded by a new graph layout. Shows up to three routes per source.
    """
    sources=list(dict.fromkeys(sources or []))[:5]
    baseline=_paths(data,sources,target,None)
    changed=_paths(data,sources,target,removed)
    paths0=[p for group in baseline.values() for p in group]
    paths1=[p for group in changed.values() for p in group]
    union={n for p in paths0+paths1 for n in p}|set(sources)|({target} if target else set())
    if len(union)>55:
        # Focus on shorter paths rather than presenting a misleading dense hairball.
        kept=(paths0+paths1)[:6]
        union={n for p in kept for n in p}|set(sources)|({target} if target else set())
    if not union:
        fig=go.Figure();fig.add_annotation(text='Choose an account and target to compare their paths.',showarrow=False)
        return fig
    focused_edges=set()
    if focus:
        try:
            focus_src, focus_no=focus.rsplit('|||',1)
            focus_paths=changed.get(focus_src,[])
            if 0 <= int(focus_no) < len(focus_paths):
                selected_path=focus_paths[int(focus_no)]
                focused_edges=set(zip(selected_path,selected_path[1:]))
        except (ValueError,TypeError):
            focused_edges=set()
    # Default to a single clear surviving route; a chosen route takes precedence.
    if not focused_edges and paths1:
        primary=min(paths1,key=len)
        focused_edges=set(zip(primary,primary[1:]))
    edges0={(a,b) for p in paths0 for a,b in zip(p,p[1:]) if a in union and b in union}
    edges1={(a,b) for p in paths1 for a,b in zip(p,p[1:]) if a in union and b in union}
    depth={}
    for p in paths0+paths1:
        for i,n in enumerate(p):
            depth[n]=min(i,depth.get(n,i))
    for s in sources:depth[s]=0
    if target:depth[target]=max((v for k,v in depth.items() if k!=target),default=0)+1
    groups=collections.defaultdict(list)
    for n in union:groups[depth.get(n,0)].append(n)
    cols=max(1,max(groups))
    pos={}
    for level,members in groups.items():
        for row,node in enumerate(sorted(members,key=lambda x:data['objects'].get(x,{}).get('name',x))):
            pos[node]=(level/cols,1-(row+1)/(len(members)+1))
    changed_nodes=set()
    if removed is not None:
        try:
            changed_record=data['edges'][int(removed)]
            changed_nodes={changed_record['source'],changed_record['target']}
        except (ValueError,TypeError,IndexError,KeyError):
            pass
    fig=make_subplots(rows=1,cols=2,subplot_titles=('BEFORE · original graph','AFTER · simulated graph' if removed is not None else 'AFTER · no change selected'),horizontal_spacing=.11)
    for panel,edges,paths in [(1,edges0,paths0),(2,edges1,paths1)]:
        for a,b in sorted(edges):
            x0,y0=pos[a];x1,y1=pos[b]
            emphasized=(panel==2 and (a,b) in focused_edges)
            muted=(panel==2 and bool(focused_edges) and not emphasized)
            color='#3b7266' if emphasized else '#d5d6d0' if muted else '#7fa296'
            width=4.8 if emphasized else 1.5 if muted else 2.6
            records=[r for r in data['edges']
                     if r['source']==a and r['target']==b
                     and (panel==1 or r['record_id']!=removed)]
            description=f"{data['objects'].get(a,{}).get('name',a)} → {data['objects'].get(b,{}).get('name',b)}"
            description+='<br>'+'<br>'.join(f"{r['relation']} · record #{r['record_id']}" for r in records[:8])
            if len(records)>8:description+=f"<br>+{len(records)-8} more records"
            fig.add_trace(go.Scatter(x=[x0,x1],y=[y0,y1],mode='lines',
                line=dict(color=color,width=width),
                hovertemplate=description+'<extra></extra>',showlegend=False),row=1,col=panel)
            ref='x' if panel==1 else 'x2'; yr='y' if panel==1 else 'y2'
            fig.add_annotation(x=x1,y=y1,ax=x0+(x1-x0)*.62,ay=y0+(y1-y0)*.62,
                               xref=ref,yref=yr,axref=ref,ayref=yr,showarrow=True,
                               arrowcolor=color,arrowwidth=max(1.3,width*.65),arrowsize=1,arrowhead=2)
        labels=[];colors=[];hover=[];xs=[];ys=[];sizes=[]
        visible={n for p in paths for n in p}
        for n in sorted(union,key=lambda x:(depth.get(x,0),x)):
            x,y=pos[n];ob=data['objects'].get(n,{})
            xs.append(x);ys.append(y);labels.append((ob.get('name',n).split('@')[0])[:22]
                            if n in sources or n==target or (panel==2 and n in changed_nodes)
                            else '');hover.append(ob.get('name',n));sizes.append(29 if n==target else 23)
            colors.append('#b85d48' if n==target else '#537b91' if n in sources else '#739a84' if n in visible else '#d3d9d3')
        fig.add_trace(go.Scatter(x=xs,y=ys,mode='markers+text',text=labels,textposition='bottom center',
                                 marker=dict(color=colors,size=sizes,line=dict(color='white',width=1.5)),
                                 hovertext=hover,hovertemplate='%{hovertext}<extra></extra>',
                                 textfont=dict(size=10,color='#182d40'),showlegend=False),row=1,col=panel)
    # Mark the selected relationship record even when an alternative path keeps
    # reachability unchanged. A record removal is not always a graph-edge deletion.
    if removed is not None:
        try:
            record=data['edges'][int(removed)]
        except (TypeError, ValueError, IndexError, KeyError):
            record=None
        if record:
            a,b=record['source'],record['target']
            still_present=graph_after_removal(data,removed).has_edge(a,b)
            if a in pos and b in pos:
                xa,ya=pos[a];xb,yb=pos[b]
                midx=(xa+xb)/2;midy=(ya+yb)/2
                if not still_present:
                    fig.add_trace(go.Scatter(x=[xa,xb],y=[ya,yb],mode='lines',
                        line=dict(color='#b85743',width=4,dash='dash'),
                        customdata=['changed','changed'],
                        hovertemplate=(
                            f"<b>Connection removed</b><br>{record['relation']} "
                            f"· record #{record['record_id']} excluded<br>"
                            f"<b>Exposure:</b> {permission_impact_summary(record,[])}"
                            "<extra></extra>"),
                        showlegend=False),row=1,col=2)
                else:
                    remaining_records=[
                        e for e in data['edges']
                        if e['source']==a and e['target']==b
                        and e['record_id']!=record['record_id']
                        and e['relation'] in TRAVERSABLE
                    ]
                    record_lines=[
                        f"{e['relation']} · record #{e['record_id']}"
                        for e in remaining_records
                    ]
                    hover_detail=(
                        '<b>Connection remains</b><br>'
                        +f"{data['objects'].get(a,{}).get('name',a)} → "
                        +f"{data['objects'].get(b,{}).get('name',b)}<br>"
                        +f"Excluded: {record['relation']} · record #{record['record_id']}<br>"
                        +'<b>Still supporting this connection:</b><br>'
                        +('<br>'.join(record_lines[:12]) if record_lines else 'Other records')
                        + (f"<br>+{len(record_lines)-12} more records" if len(record_lines)>12 else '')
                        + '<br><b>Exposure:</b> ' + permission_impact_summary(record,remaining_records)
                    )
                    powerful=bool({r['relation'] for r in remaining_records} & SENSITIVE_RIGHTS)
                    cue_color='#c17a2f' if powerful else '#b49358'
                    fig.add_trace(go.Scatter(x=[xa,xb],y=[ya,yb],mode='lines',
                        line=dict(color=cue_color,width=5 if powerful else 3,dash='dot'),
                        customdata=['changed','changed'],
                        hovertemplate=hover_detail+'<extra></extra>',
                        showlegend=False),row=1,col=2)
                    # Plotly's line hover has a narrow hit area. Add an explicit
                    # hover hotspot at the middle of the dotted connection.
                    fig.add_trace(go.Scatter(x=[midx],y=[midy],
                        mode='markers+text',text=['◆' if powerful else '•'],
                        textposition='top center',
                        textfont=dict(size=15 if powerful else 13,color=cue_color),
                        marker=dict(size=28,color=cue_color,opacity=.06),
                        customdata=['changed'],
                        hovertemplate=hover_detail+'<extra></extra>',
                        showlegend=False),row=1,col=2)
                # Point directly at the modified connection, without a full explanation panel.
                fig.add_annotation(
                    x=midx,y=midy,xref='x2',yref='y2',
                    text=('<b>Hover / click: remaining rights</b>' if still_present
                          else '<b>Hover / click: removed permission</b>'),
                    showarrow=True,arrowhead=0,arrowwidth=1.5,
                    arrowcolor='#af7531' if still_present else '#b85743',
                    ax=-66,ay=-42,
                    bgcolor='#fff9ed' if still_present else '#fff2ef',
                    bordercolor='#ce9a43' if still_present else '#b85743',
                    borderwidth=1,borderpad=5,
                    font=dict(size=11,color='#49352a'))
                # Lines and a small change marker carry the result; evidence lives on hover.
                if not still_present:
                    fig.add_trace(go.Scatter(x=[midx],y=[midy],mode='markers',
                        marker=dict(size=16,color='#b85743',symbol='x'),
                        customdata=['changed'],
                        hovertemplate=(f"<b>Connection removed</b><br>{record['relation']} "
                                       f"#{record['record_id']} excluded<extra></extra>"),
                        showlegend=False),row=1,col=2)
            else:
                fig.add_annotation(x=.74,y=1.12,xref='paper',yref='paper',
                   showarrow=False,text='Selected record excluded; not on displayed sample paths',
                   font=dict(size=10,color='#a64037'))
    fig.update_xaxes(visible=False,range=[-.065,1.065],fixedrange=True)
    fig.update_yaxes(visible=False,range=[-.10,1.10],fixedrange=True)
    fig.update_layout(template='plotly_white',paper_bgcolor='white',plot_bgcolor='white',
                      margin=dict(l=14,r=14,t=55,b=18),height=500,font=dict(family='Arial',color='#273a36',size=12),
                      hovermode='closest',dragmode=False)
    return fig
