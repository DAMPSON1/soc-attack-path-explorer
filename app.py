"""BloodHound sample graph explorer; exploratory graph reachability, not exploit validation."""
from pathlib import Path
import collections, os, math, uuid, tempfile, base64, binascii, time, threading
import dash
from dash import Dash, html, dcc, Input, Output, State, ctx
import dash_cytoscape as cyto
import networkx as nx
import plotly.graph_objects as go
from data_engine import removal_ids, load_data, candidates, analyze, summary, graph_after_removal, structural_indicators, simulation_impact, TRAVERSABLE
from community_views import overview as community_overview, extract as community_extract
from visual_modes import containment_graph, hierarchy, target_radius, explore, explore_overview
from simulation_views import comparison_figure, path_delta, permission_impact_summary
from permission_guide import PERMISSIONS, catalog, entry, dataset_terms, SOURCES
from investigation_options import simulation_record_options
from data_import import prepare_input, ImportValidationError, MAX_UPLOAD_BYTES
from flask import session

ROOT = Path(__file__).resolve().parent
DATA_ZIP = ROOT/'ad_sampledata.zip' if os.environ.get('SOC_CLOUD_MODE')=='1' else Path(os.environ.get('BLOODHOUND_ZIP', ROOT/'ad_sampledata.zip'))
SOURCE_LABEL = 'Sample dataset' if DATA_ZIP.resolve()==(ROOT/'ad_sampledata.zip').resolve() else 'Imported dataset'
BASE_DATA = load_data(ROOT/'ad_sampledata.zip')
CLOUD = os.environ.get('SOC_CLOUD_MODE')=='1'
# Dataset handles are kept on the local Python server; user-uploaded files are never exposed
# as URLs, uploaded to a third party, or saved as permanent application assets.
REGISTRY = {'sample': {'data':BASE_DATA, 'path':ROOT/'ad_sampledata.zip',
                      'label':'Sample dataset', 'created':time.time()}}
REGISTRY_LOCK=threading.RLock()
# Local-only program: a single browser session may select a separate dataset without
# changing the data visible to another browser session.
def active_key():
    try:
        token=session.get('active_dataset','sample')
    except RuntimeError:
        token='sample'
    with REGISTRY_LOCK:
        return token if token in REGISTRY else 'sample'

def active_entry():
    with REGISTRY_LOCK:
        return REGISTRY[active_key()]

def active_data():
    return active_entry()['data']

def active_users():
    return candidates(active_data())[0]

def active_targets():
    return candidates(active_data())[1]

def active_ids():
    users,targets=candidates(active_data())
    return [k for k,_ in users],[k for k,_ in targets]

def active_extra_targets():
    data=active_data()
    _,targets=candidates(data)
    extras=[(k,v) for k,v in data['objects'].items() if v['type'] in ('Group','Computer','User','Enterpriseca','Rootca','Aiaca') and k in data['graph'] and any(t in v['name'].upper() for t in ('DOMAIN ADMINS@','ENTERPRISE ADMINS@','SCHEMA ADMINS@','DNSADMINS@','KRBTGT@','EXTDC01.','UNCON.','WRAITH-EXTCA','ADMINISTRATORS@'))]
    extras=sorted(extras,key=lambda x:x[1]['name'])
    for k,v in targets:
        if k not in {i for i,_ in extras}: extras.append((k,v))
    # Fallback for minimal valid generic schemas with no privileged naming convention:
    # explicit highest in-degree groups may be inspected but are not labeled privileged.
    if not extras:
        extras=[(k,v) for k,v in data['objects'].items() if v['type']=='Group'][:40]
    return extras

def active_org_graph():
    entry=active_entry()
    if 'org' not in entry:
        with REGISTRY_LOCK:
            if 'org' not in entry:
                entry['org']=containment_graph(entry['path'],entry['data']['objects'])
    return entry['org']

START_USERS,START_TARGETS=candidates(BASE_DATA)
START_TARGET=START_TARGETS[0][0]
START_DEFAULT=[sid for sid, ob in START_USERS if nx.has_path(BASE_DATA['graph'],sid,START_TARGET)][:3]
START_METRICS=summary(BASE_DATA)
GUIDE = {
 'MemberOf':('Membership','The starting identity belongs to this group.'),
 'GenericAll':('Broad permissions','Broad control over an object; actual use depends on the target and circumstances.'),
 'GenericWrite':('Write access','May allow changing some properties of the target object.'),
 'WriteDacl':('Change permissions','May permit editing the target access control list.'),
 'WriteOwner':('Change ownership','May permit changing ownership of the target object.'),
 'AddMember':('Modify group membership','May allow adding an identity to a group.'),
 'AdminTo':('Local administration','Administrative access relationship requiring verification.'),
 'HasSession':('Observed session','A session relationship; not by itself proof of an exploitable route.'),
 'GetChangesAll':('Directory replication right','A directory replication permission; assess together with other required rights.'),
}
COLORS={'User':'#397dcc','Group':'#885bbf','Computer':'#168e89','Domain':'#db9652','Unresolved':'#94a3b8'}
app=Dash(__name__,title='Identity Relationship and Attack Path Explorer | BloodHound',suppress_callback_exceptions=True)
server=app.server
server.secret_key=os.environ.get('SOC_SESSION_SECRET') or os.urandom(32)
server.config['MAX_CONTENT_LENGTH']=40 * 1024 * 1024
server.config['SESSION_COOKIE_HTTPONLY']=True
server.config['SESSION_COOKIE_SAMESITE']='Lax'

# Interactive alternatives: rendered from the bundled sample dataset.
# Separate browser pages keep the primary investigation dashboard uncluttered.
from functools import lru_cache
from flask import Response
from alternatives import parallel_coordinates, sunburst

@lru_cache(maxsize=2)
def _alternative_html(which):
    if which == 'parallel':
        figure = parallel_coordinates(BASE_DATA)
        page_title = 'Parallel Coordinates'
    elif which == 'sunburst':
        figure = sunburst(BASE_DATA, ROOT / 'ad_sampledata.zip')
        page_title = 'Sunburst'
    else:
        raise ValueError('Unknown alternative')
    chart = figure.to_html(full_html=False, include_plotlyjs=True,
                           config={'responsive': True, 'displaylogo': False})
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>' + page_title + ' | Identity Relationship and Attack Path Explorer</title>'
        '<style>body{font-family:Arial,sans-serif;margin:0;background:#f5f7fa;color:#14253c}'
        'header{background:#132742;color:white;padding:18px 28px;display:flex;justify-content:space-between;align-items:center}'
        'a{color:inherit}main{margin:24px auto;max-width:1400px;padding:0 20px}'
        '.plotly-graph-div{width:100%!important}</style></head><body>'
        '<header><strong>IDENTITY RELATIONSHIP AND ATTACK PATH EXPLORER · ' + page_title + '</strong>'
        '<a href="/">Back to dashboard</a></header>'
        '<main>' + chart + '</main></body></html>'
    )

@server.route('/alternatives/parallel-coordinates')
def alternatives_parallel_page():
    return Response(_alternative_html('parallel'), mimetype='text/html')

@server.route('/alternatives/sunburst')
def alternatives_sunburst_page():
    return Response(_alternative_html('sunburst'), mimetype='text/html')


def option(seq):
 return [{'label':v['name'],'value':k} for k,v in seq]

def name(id):
 return active_data()['objects'].get(id,{}).get('name',id)

def short(id):
 return name(id).split('@')[0][:18]

def layout_elements(paths, sources, target, mode, removed=None):
 DATA=active_data()
 active=set(sources)|({target} if target else set()); counts=collections.Counter(); edgepairs=set(); depths={}
 for src, ppaths in paths.items():
  for path in ppaths:
   active.update(path)
   counts.update(path[1:-1])
   edgepairs.update(zip(path,path[1:]))
   for depth,node in enumerate(path):depths[node]=min(depth,depths.get(node,depth))
 # Position paths by graph distance, but keep target on the far right.
 if target in active:depths[target]=max([d for n,d in depths.items() if n!=target],default=0)+1
 groups=collections.defaultdict(list)
 for n in sorted(active,key=lambda v:(depths.get(v,0),short(v))): groups[depths.get(n,0)].append(n)
 width=900; height=420; stages=max(1,len(groups)-1)
 coords={}
 for stage, members in groups.items():
  for j,node in enumerate(members):
   coords[node]={'x':70+stage*760/stages,'y':height*(j+1)/(len(members)+1)}
 # Distinguish equal short names across domains without truncating routine labels.
 visible_names=collections.Counter(name(n).split('@')[0].upper() for n in active)
 elems=[]
 for id in sorted(active):
  ob=DATA['objects'][id]; typ=ob['type']; shared=counts[id]>=2 and id not in sources and id!=target
  classes=['node']
  if id in sources: classes.append('source')
  if id==target: classes.append('target')
  if shared: classes.append('shared')
  if id not in depths and id not in sources:classes.append('isolated')
  elems.append({'data':{'id':id,'label':(name(id).split('@')[0][:38]+('…' if len(name(id).split('@')[0])>38 else '')+('\n'+ob['domain'] if visible_names[name(id).split('@')[0].upper()]>1 and ob.get('domain') else '')),'full':name(id),'kind':typ,'domain':ob['domain'],'description':ob['description'],'shared':counts[id]},'position':coords[id],'classes':' '.join(classes)})
 records_by_pair=collections.defaultdict(list)
 for e in DATA['edges']:
  a,b=e['source'],e['target']
  if e['record_id'] in removal_ids(removed) or e['relation'] not in TRAVERSABLE:continue
  if (a,b) in edgepairs:
   records_by_pair[(a,b)].append(e)
 attention={'GenericAll','WriteDacl','WriteOwner','AddMember','GetChangesAll','AdminTo','ForceChangePassword'}
 for (a,b),records in records_by_pair.items():
  relations=list(dict.fromkeys(e['relation'] for e in records))
  label=(relations[0]+' ×'+str(len(records)) if len(relations)==1 and len(records)>1
         else relations[0] if len(relations)==1 else relations[0]+' +'+str(len(relations)-1))
  needs_review=any(r in attention for r in relations)
  elems.append({'data':{'id':'edge-'+str(len(elems)),'source':a,'target':b,
    'relation':relations[0], 'relations':relations, 'record_ids':[e['record_id'] for e in records],
    'record_details':[{'relation':e['relation'],'record_id':e['record_id']} for e in records],
    'record_count':len(records),'label':label,'evidence':records[0]['evidence'],
    'review':needs_review},
    'classes':'link'+(' review-link' if needs_review else '')})
 return elems,counts

STYLE=[
 {'selector':'node','style':{'label':'data(label)','background-color':'#718096','width':49,'height':49,'font-size':11,'font-weight':600,'color':'#263449','text-valign':'bottom','text-margin-y':11,'text-background-color':'#ffffff','text-background-opacity':.93,'text-background-padding':'3px','text-wrap':'wrap','text-max-width':'138px','border-width':3,'border-color':'#fff','overlay-padding':7}},
 {'selector':'node[kind="User"]','style':{'background-color':'#397dcc'}},
 {'selector':'node[kind="Group"]','style':{'background-color':'#885bbf'}},
 {'selector':'node[kind="Computer"]','style':{'background-color':'#168e89'}},
 {'selector':'.source','style':{'border-color':'#1d4ed8','border-width':4,'width':50,'height':50}},
 {'selector':'.target','style':{'background-color':'#e45c59','border-color':'#b91c1c','width':63,'height':63,'font-size':11}},
 {'selector':'.shared','style':{'border-color':'#fbbf24','border-width':7,'width':57,'height':57}},
 {'selector':'node[kind="Domain"]','style':{'shape':'round-rectangle','background-color':'#e59b33','width':70,'height':44}},
 {'selector':'node[kind="Ou"]','style':{'shape':'round-rectangle','background-color':'#14b8a6','width':60,'height':37}},
 {'selector':'node[kind="Computer"]','style':{'shape':'rectangle'}},
 {'selector':'edge.review-link','style':{'line-color':'#cd9746','target-arrow-color':'#cd9746','width':4}},
 {'selector':'.dimmed','style':{'opacity':0.10,'text-opacity':0.05}},
 {'selector':'.spotlight','style':{'border-color':'#f59e0b','border-width':7,'opacity':1}},
 {'selector':'edge.spotlight','style':{'line-color':'#f59e0b','target-arrow-color':'#f59e0b','width':5,'opacity':1}},
 {'selector':'.isolated','style':{'opacity':.35}},
 {'selector':'edge','style':{'curve-style':'bezier','line-color':'#43b89c','target-arrow-color':'#43b89c','target-arrow-shape':'triangle','arrow-scale':1.05,'width':3,'opacity':.7,'label':'data(label)','font-size':12,'color':'#465669','text-rotation':'autorotate','text-background-color':'#fff','text-background-opacity':.95,'text-background-padding':'3px'}},
 {'selector':':selected','style':{'overlay-color':'#60a5fa','overlay-opacity':.18,'overlay-padding':9}}
]

# GRAPH-STRUCTURAL INDICATORS. These are not security risk scores or proof of exploitability.
# For each target, reverse BFS finds directed paths without running all-pairs traversals.
def metric_rows(domain, removed=None):
    DATA=active_data()
    USER_IDS,TARGET_IDS=active_ids()
    items=structural_indicators(DATA, USER_IDS, TARGET_IDS, removed)
    for row in items:
        row['label']=short(row['id'])
        row['domain']=DATA['objects'][row['id']]['domain']
    items.sort(key=lambda r:(-r['targets'], r['shortest'] if r['shortest'] is not None else 999,
                             -r['direct_out'],r['label']))
    return [m for m in items if domain=='ALL' or m['domain'].upper()==(domain or '').upper()]

MAX_COMPARE=20

def scoped_accounts(domain, removed=None):
    return metric_rows(domain, removed)

def chart_shell(fig,height=305):
    fig.update_layout(template='plotly_white',paper_bgcolor='white',plot_bgcolor='white',
        margin=dict(l=68,r=22,t=26,b=38),height=height,font=dict(family='Arial',size=12,color='#28425d'))
    return fig

def ranking_figure(domain,selected,removed=None):
    rows=[m for m in scoped_accounts(domain,removed) if m['targets']>0][:12]
    if not rows:
        return chart_shell(go.Figure().add_annotation(text='No accounts reach indexed high-value targets in this scope',showarrow=False))
    counts=[m['targets'] for m in rows][::-1]
    fig=go.Figure(go.Bar(y=[m['label'] for m in rows][::-1],x=counts,
        orientation='h',marker_color=['#326aa6' if m['id'] in (selected or []) else '#5fa6a3' for m in rows][::-1],
        marker_line_color='#ffffff',marker_line_width=1,
        text=counts,textposition='outside',cliponaxis=False,
        customdata=[m['id'] for m in rows][::-1],hovertemplate='%{y}<br>Reachable high-value targets: %{x}<extra></extra>'))
    # Each bar is the actual target count: selected color replaces teal, never stacks.
    fig.update_layout(barmode='group',bargap=0.24,showlegend=False)
    fig.update_xaxes(title='High-value targets reachable',dtick=1,range=[0,max(counts)+1.3])
    fig.update_layout(margin=dict(l=175,r=35,t=18,b=44),height=410,font=dict(size=13,color='#28425d'))
    return fig

def matrix_figure(domain, selected, removed=None, scope="selected", target=None, target_mode="selected"):
    DATA=active_data()
    rows=scoped_accounts(domain,removed)
    picked=[m for m in rows if m['id'] in (selected or [])]
    high=[m for m in rows if m['targets']>1 and m['id'] not in (selected or [])]
    partial=[m for m in rows if m['targets']==1 and m['id'] not in (selected or [])]
    none=[m for m in rows if m['targets']==0 and m['id'] not in (selected or [])]
    ordered=picked+high[:8]+partial[:6]+none[:5]+high[8:]+partial[6:]+none[5:]
    shown=picked[:MAX_COMPARE] if scope=='selected' else ordered[:MAX_COMPARE]
    eligible=[k for k,ob in active_extra_targets()
              if k in DATA['graph'] and (domain=='ALL' or ob['domain'].upper()==(domain or '').upper())]
    if target and target in DATA['graph'] and target not in eligible:
        eligible.insert(0,target)
    if target_mode=='selected':
        targets=[target] if target in DATA['graph'] else []
    else:
        targets=eligible
    if not shown or not targets:
        fig=go.Figure()
        fig.add_annotation(text='Select accounts and a high-value target to compare reachability',
                           showarrow=False)
        return chart_shell(fig,340)
    graph=graph_after_removal(DATA,removed)
    rev=graph.reverse(copy=False)
    distances={t:nx.single_source_shortest_path_length(rev,t) for t in targets}
    cells=[[1 if m['id'] in distances[t] else 0 for t in targets] for m in shown]
    hop_text=[[f"{distances[t][m['id']]} {'hop' if distances[t][m['id']]==1 else 'hops'}"
               if m['id'] in distances[t] else '—'
               for t in targets] for m in shown]
    labels=[]
    for t in targets:
        ob=DATA['objects'].get(t,{})
        label=ob.get('name',t).split('@')[0]
        if labels.count(label)>0:
            label=ob.get('name',t)
        labels.append(label)
    fig=go.Figure(go.Heatmap(
        z=cells,x=labels,y=[m['label'] for m in shown],
        text=hop_text,texttemplate='%{text}',textfont=dict(size=12),
        customdata=[[m['id']+'|||'+t for t in targets] for m in shown],
        colorscale=[[0,'#f1ece5'],[.49,'#f1ece5'],[.5,'#7aa59a'],[1,'#7aa59a']],
        zmin=0,zmax=1,showscale=False,xgap=3,ygap=3,
        hovertemplate='<b>%{y} → %{x}</b><br>Shortest path: %{text}<extra></extra>'))
    fig.update_yaxes(autorange='reversed',tickfont=dict(size=11))
    fig.update_xaxes(tickangle=-28,tickfont=dict(size=11))
    fig.update_layout(template='plotly_white',paper_bgcolor='white',plot_bgcolor='white',
        margin=dict(l=155,r=25,t=26,b=95),height=max(265,min(680,195+len(shown)*38)),
        width=max(390,180+len(targets)*118),font=dict(family='Arial',size=12,color='#28425d'))
    if target in targets and target_mode!='selected':
        index=targets.index(target)
        fig.add_shape(type='rect',x0=index-.49,x1=index+.49,y0=-.48,y1=len(shown)-.52,
            line=dict(color='#ae603a',width=3),fillcolor='rgba(0,0,0,0)')
    return fig


def dimensions_figure(domain,selected,removed=None):
    scoped=scoped_accounts(domain,removed)
    # Bring a controlled mix of reachable / partially reachable / not reachable
    # accounts into the multivariate view, keeping sample-size limits explicit.
    high=sorted([m for m in scoped if m['targets']>1],key=lambda m: (-(m['shortest'] or 0),-m['direct_out']))[:18]
    partial=[m for m in scoped if m['targets']==1][:8]
    zeros=[m for m in scoped if m['targets']==0][:9]
    rows=high+partial+zeros
    # Include selected accounts, even if outside the top 35.
    ids={m['id'] for m in rows}
    rows += [m for m in scoped_accounts(domain,removed) if m['id'] in (selected or []) and m['id'] not in ids]
    if not rows:
        return chart_shell(go.Figure().add_annotation(text='No reachable accounts to compare',showarrow=False))
    targets=[m['targets'] for m in rows]
    lengths=[m['shortest'] or 0 for m in rows]
    degrees=[math.log1p(m['direct_out']) for m in rows]
    sel=[1 if m['id'] in (selected or []) else 0 for m in rows]
    fig=go.Figure(go.Parcoords(line=dict(color=sel,colorscale=[[0,'#c5d3e2'],[.49,'#c5d3e2'],[.5,'#ed8c35'],[1,'#ed8c35']],cmin=0,cmax=1,showscale=False),
       dimensions=[dict(range=[0,max(1,max(targets))],label='Targets reachable',values=targets),
         dict(range=[0,max(2,max(lengths))],label='Shortest hops',values=lengths),
         dict(range=[0,max(2,max(degrees))],label='Log(1 + outgoing pairs)',values=degrees)]))
    fig.update_layout(margin=dict(l=70,r=70,t=64,b=36))
    return chart_shell(fig,490)

def card(title, content, cls='panel'):
    # Dash components must receive a flat list of children.
    children = [html.H3(title, className='panel-title')]
    if isinstance(content, (list, tuple)):
        children.extend(content)
    else:
        children.append(content)
    return html.Div(children, className=cls)

def field(label,component):
 return html.Div([html.Label(label,className='field-label'),component],className='field')

def serve_layout():
 DATA=active_data()
 METRICS=summary(DATA)
 USERS,TARGETS=candidates(DATA)
 EXTRA_TARGETS=active_extra_targets()
 TARGET=TARGETS[0][0] if TARGETS else (EXTRA_TARGETS[0][0] if EXTRA_TARGETS else None)
 DEFAULT=[sid for sid,ob in USERS if TARGET and nx.has_path(DATA['graph'],sid,TARGET)][:3]
 SOURCE_LABEL=active_entry()['label']
 return html.Div(className='app',children=[
 html.Header(className='topbar',children=[
  html.Div([html.Div('◈',className='brand-icon'),html.Div([html.Div('IDENTITY RELATIONSHIP AND ATTACK PATH EXPLORER',className='brand'),html.Div('Investigate privileged-access relationships',className='subbrand')])],className='brand-row'),
  html.Div([
    html.A('Parallel Coordinates',href='/alternatives/parallel-coordinates',target='_blank',
           style={'color':'#eaf6ff','marginRight':'16px','textDecoration':'underline'}),
    html.A('Sunburst',href='/alternatives/sunburst',target='_blank',
           style={'color':'#eaf6ff','marginRight':'20px','textDecoration':'underline'}),
    html.Span(SOURCE_LABEL,className='status')
  ],style={'display':'flex','alignItems':'center','gap':'8px','flexWrap':'wrap'})]),
 html.Div(className='content',children=[
  dcc.Location(id='source-refresh',refresh=True),
  html.Details(className='source-panel',open=False,children=[
   html.Summary([html.Span('Data Source',className='source-heading'),html.Span('Current: '+SOURCE_LABEL,className='source-current')]),
   html.Div(className='source-body',children=[
    html.Div(className='source-upload-column',children=[
     html.H3('Upload a dataset'),
     html.P('Select a JSON file or BloodHound ZIP archive.',className='source-subtitle'),
     dcc.Upload(id='json-upload',multiple=False,disabled=CLOUD,
       children=html.Div([html.Div('↑',className='upload-icon'),
                          html.Div('Choose a file',className='upload-title'),
                          html.Div('JSON or ZIP · up to 25 MB',className='upload-description')],className='upload-inner'),
       className='upload-zone'),
     html.Div(id='upload-feedback',children='No file selected',className='source-feedback')
    ]),
    html.Div(className='source-actions',children=[
     html.H3('Load data'),
     html.P('Review the file details, then load it into the dashboard.',className='source-subtitle'),
     html.Button('Load selected dataset',id='confirm-dataset',n_clicks=0,className='primary-btn load-dataset-btn',disabled=CLOUD),
     html.Button('Use sample dataset',id='restore-dataset',n_clicks=0,className='secondary-btn sample-dataset-btn'),
     
     html.Div('Current dataset',className='source-label'),
     html.Div(SOURCE_LABEL,className='source-active-name')
    ]),
    dcc.Store(id='pending-dataset',storage_type='memory')
   ])
  ]),
  html.Div(className='headline',children=[html.H1('Discover relationships and investigate access paths')]),
  html.Div(html.Span(id='reached'),style={'display':'none'}),
  html.Div(className='workspace',children=[
   html.Aside(className='side',children=[
    card('01  Investigation scope',[
     field('Domain',dcc.Dropdown(id='domain',options=[{'label':'All domains','value':'ALL'}]+[{'label':d,'value':d} for d in sorted(DATA['domains'])],value='ALL',clearable=False)),
     field('High-value target',dcc.Dropdown(id='target',options=option(EXTRA_TARGETS),value=TARGET,clearable=False)),
     html.Div(dcc.Dropdown(id='accounts',options=option(USERS),value=DEFAULT,multi=True),style={'display':'none'})]),
    card('Select investigation accounts',[
     dcc.Input(id='account-search',type='search',placeholder='Search accounts…',className='account-search'),
     html.Div(id='account-button-grid',className='account-button-grid'),
     html.Div('Count = reachable targets',className='account-picker-footnote')],cls='panel account-picker-panel'),
   ]),
   html.Main(className='center',children=[
    dcc.Tabs(id='main-view',value='network-view',className='view-tabs',children=[
     dcc.Tab(label='1 · Attack-path network',value='network-view',className='view-tab',selected_className='view-tab-selected',children=[
      html.Div(className='canvas-header',children=[
        html.H3('Attack paths'),
        html.Div([html.Span('●',style={'color':'#397dcc'}),' User · ',
                  html.Span('●',style={'color':'#885bbf'}),' Group · ',
                  html.Span('■',style={'color':'#168e89'}),' Computer · ',
                  html.Span('●',style={'color':'#e45c59'}),' Target · ',
                  html.Span('━',style={'color':'#cd9746'}),' Review'],
                 className='legend')]),
      html.Div([html.Button('Reset focus',id='clear-highlight',n_clicks=0,className='secondary-btn')],className='graph-quick-actions'),
      html.Details([html.Summary('Graph appearance'),
        html.Div([
          html.Div([html.Label('Relationship labels',className='field-label'),
            dcc.Slider(id='edge-label-size',min=9,max=25,step=1,value=15,
              marks={9:'Small',17:'Medium',25:'Large'},updatemode='drag')],className='graph-slider'),
          html.Div([html.Label('Node size',className='field-label'),
            dcc.Slider(id='node-size',min=20,max=70,step=2,value=34,
              marks={20:'Small',44:'Medium',70:'Large'},updatemode='drag')],className='graph-slider')
        ],className='graph-appearance-controls')],className='graph-settings-toggle'),
      html.Div('ⓘ  Hover or click a connection for bundled permissions and record IDs · +N = extra types',
               className='network-hover-hint'),
      html.Div([
        cyto.Cytoscape(id='network',elements=[],layout={'name':'preset','fit':True,'padding':95},stylesheet=STYLE,style={'width':'100%','height':'560px'},responsive=True,minZoom=.25,maxZoom=2.5,wheelSensitivity=.18),
        html.Div(id='edge-hover-card',className='edge-hover-card',style={'display':'none'})
      ],className='network-interactive-area'),
      html.Div(className='graph-footer',children=[html.Span(id='graph-caption')]),
      html.Details([html.Summary('Display options'),
       html.Div([
        field('Visualization mode',dcc.Dropdown(id='viz-mode',options=[{'label':'Attack paths (original)','value':'paths'},{'label':'AD hierarchy tree','value':'hierarchy'},{'label':'Target-centered radial','value':'target'}],value='paths',clearable=False)),
        field('Graph layout (attack paths only)',dcc.Dropdown(id='graph-layout',options=[{'label':'Path layers (recommended)','value':'preset'},{'label':'Force-directed (CoSE)','value':'cose'},{'label':'Circular','value':'circle'},{'label':'Breadth-first','value':'breadthfirst'}],value='preset',clearable=False)),
        field('Graph scope (radial)',dcc.RadioItems(id='graph-scope',value='focus',inline=True,
            options=[{'label':' Selected focus','value':'focus'},
                     {'label':' Overall sample','value':'overall'}])),
        field('Max hops (radial)',dcc.Dropdown(id='max-hops',options=[{'label':str(n),'value':n} for n in (1,2,3,4)],value=2,clearable=False))
       ],className='network-display-grid'),
       html.Details([html.Summary('How this view works'),html.Div(id='mode-explanation',className='hint')],className='network-mode-help')
      ],className='network-display-toolbar'),
      html.Details([html.Summary('Path summary'),html.Div(id='analysis',className='path-cards')],className='below-panel path-summary-toggle')
     ]),
     dcc.Tab(label='2 · Reachability matrix',value='matrix-view',className='view-tab',selected_className='view-tab-selected',children=[
      html.Div(className='tab-content',children=[html.H3('Reachability matrix'),
       html.P('Cell value = shortest path in hops · — = no route · Click a cell to inspect the route',className='matrix-key'),
       html.Div(id='matrix-selection-summary',style={'display':'none'}),
       html.Div([
         html.Div([html.Label('Accounts',className='field-label'),dcc.RadioItems(id='matrix-scope',options=[{'label':' Selected accounts','value':'selected'},{'label':' Compare more accounts','value':'overview'}],value='selected',inline=True)],className='matrix-control-group'),
         html.Div([html.Label('Targets',className='field-label'),dcc.RadioItems(id='matrix-target-mode',options=[{'label':' Selected target','value':'selected'},{'label':' Compare all targets','value':'all'}],value='selected',inline=True)],className='matrix-control-group')
       ],className='matrix-controls'),
       html.Div(dcc.Graph(id='reach-matrix',config={'displayModeBar':False,'responsive':False}),className='matrix-scroll')])
     ]),
     dcc.Tab(label='3 · Before / after simulation',value='simulation-view',className='view-tab',selected_className='view-tab-selected',children=[
      html.Div(className='tab-content',children=[html.H3('Simulate permission removal'),
       html.Div([
         dcc.RadioItems(id='record-source',value='paths',inline=True,
           options=[{'label':' On path','value':'paths'},
                    {'label':' All records','value':'all'}],
           labelStyle={'marginRight':'20px'})],className='record-scope-control'),
       html.Div([html.Div([html.Label('Relationship records to test',className='field-label'),
         dcc.Dropdown(id='remove-edge',placeholder='Type a record ID, permission or object name',
                      searchable=True,clearable=True,multi=True),
         html.Small('Type directly in this box to search all records; choose one or more results.',
                    className='record-choice-note')],
           style={'flex':'1','minWidth':'260px'}),
          html.Div([html.Button('Simulate removal',id='remove',n_clicks=0,className='primary-btn',disabled=True),html.Button('Restore',id='reset',n_clicks=0,className='secondary-btn')],className='button-row')],className='simulation-toolbar'),
       html.Div([
         html.Span([html.Span(className='legend-line remaining'),' Selected surviving route']),
         html.Span([html.Span(className='legend-line context-line'),' Other displayed connections']),
         html.Span([html.Span(className='legend-line removed'),' Removed connection']),
         html.Span([html.Span(className='legend-line supported'),' Record removed; connection remains'])
       ],className='simulation-legend',id='simulation-key'),
       html.Div('ⓘ  Hover over the amber dotted line to see remaining permissions.',
                className='simulation-hover-hint'),
       dcc.Graph(id='simulation-compare',config={'displayModeBar':False,'responsive':True},style={'height':'425px'}),
       html.Div(id='simulation-click-evidence',className='simulation-click-evidence',style={'display':'none'}),
       html.Div(id='simulation-impact',className='impact-strip'),
       html.Div(id='simulation-account-deltas',className='account-delta-grid'),
       html.Div([
         html.Label('Explore a remaining route',className='field-label'),
         dcc.Dropdown(id='sim-route',options=[],value=None,clearable=False,placeholder='Select a displayed route')
       ],id='sim-route-panel',className='simulation-route-picker'),
       html.Details([html.Summary('Investigation details'),
         html.Div(id='simulation-explanation',className='simulation-explanation'),
         html.Div(id='sim-status',className='simulation-status')],
         className='simulation-detail-toggle')
     ])
     ]),
     dcc.Tab(label='4 · Community exploration',value='community-view',className='view-tab',selected_className='view-tab-selected',children=[
      html.Div(className='tab-content',children=[
       html.H3('Discover connected communities'),
       html.P('Each circle represents a community detected from modeled directory connections. Size represents members; arrows and numbers show directed connections between communities. Select a circle or use the list to extract a community.'),
       html.Div(id='community-caption',className='hint'),
       cyto.Cytoscape(id='community-overview',elements=[],layout={'name':'cose','animate':False,'fit':True,'padding':35},style={'height':'380px','width':'100%'},stylesheet=[
        {'selector':'node','style':{'background-color':'data(color)','width':'data(size)','height':'data(size)','label':'data(label)','font-size':12,'text-valign':'center','color':'#fff','text-outline-color':'#334155','text-outline-width':1}},
        {'selector':'edge','style':{'width':'data(weight)','line-color':'#94a3b8','target-arrow-color':'#94a3b8','target-arrow-shape':'triangle','curve-style':'bezier','label':'data(label)','font-size':10}}]),
       field('Extract community',dcc.Dropdown(id='community-select',clearable=False)),
       field('Context beyond extracted members (hops)',dcc.Dropdown(id='community-hops',options=[{'label':str(n),'value':n} for n in range(5)],value=0,clearable=False)),
       html.H3('Extracted relationships'),html.Div(id='community-detail-caption',className='hint'),
       cyto.Cytoscape(id='community-detail',elements=[],layout={'name':'cose','animate':False,'fit':True,'padding':35},style={'height':'480px','width':'100%'},stylesheet=[
        {'selector':'node','style':{'background-color':'data(color)','label':'data(label)','width':30,'height':30,'font-size':11,'text-valign':'bottom','text-wrap':'wrap','text-max-width':115}},
        {'selector':'node[connector > 0]','style':{'border-width':3,'border-color':'#e09b32'}},
        {'selector':'edge','style':{'line-color':'#aab7c4','width':2,'target-arrow-shape':'triangle','target-arrow-color':'#aab7c4','curve-style':'bezier'}},
        {'selector':'edge[cross = 1]','style':{'line-color':'#d58a35','target-arrow-color':'#d58a35','width':3}}]),
       html.Div('Color = community · Amber outline = connects to another community · Amber line = cross-community relationship',className='hint'),
       html.Div(id='community-evidence',className='hint'),
       html.H4('Cross-community connectors'),html.Div(id='community-connectors'),
       field('Investigate a member account',dcc.Dropdown(id='community-account',clearable=True,placeholder='Select an account')),
       html.Button('Investigate paths to selected target',id='community-investigate',n_clicks=0,className='primary-btn')
      ])]),
    ]),
   ]),
   html.Aside(className='right',children=[
    card('Details on demand',html.Div(id='details',children='Hover over a circle or link for details.'),cls='panel details-panel'),
    html.Details([html.Summary('Permission dictionary · plain-language reference'),
      html.P('Standalone reference. Search by right or relationship name; it does not change the graph.',
             className='permission-intro'),
      dcc.Dropdown(id='permission-select',
                   options=[{'label':key+(' · New in dataset' if key not in PERMISSIONS else ''),
                             'value':key} for key in catalog(DATA)],
                   placeholder='Search any right or observed relationship',clearable=True,searchable=True),
      html.Div(f'{len(PERMISSIONS)} explained entries · {len(dataset_terms(DATA)-set(PERMISSIONS))} dataset terms needing verification',
               className='permission-count'),
      html.Div(id='permission-definition',className='permission-definition')],className='panel permission-guide-panel'),
    card('Step-by-step path',html.Div(id='walkthrough'),cls='panel walk-panel'),

   ])
  ]),
  html.Footer('Identity Relationship and Attack Path Explorer · Information Visualization Project',className='footer')
 ]),
 dcc.Store(id='removed-store'),
 dcc.Store(id='node-focus-store')
])
app.layout=serve_layout


@app.callback(Output('upload-feedback','children'),Output('pending-dataset','data'),
              Input('json-upload','contents'),State('json-upload','filename'),prevent_initial_call=True)
def preview_upload(contents,filename):
    if CLOUD:return 'File upload is available in the local version.',None
    if not contents or not filename:return 'Choose a .json or .zip file.',None
    suffix=Path(filename).suffix.lower()
    if suffix not in ('.json','.zip'):
        return 'Rejected: only generic JSON (.json) and compatible BloodHound JSON (.zip) are accepted.',None
    try:
        prefix,payload=contents.split(',',1)
        if 'base64' not in prefix or len(payload)>MAX_UPLOAD_BYTES*4//3+16:
            raise ImportValidationError('File exceeds the allowed 25 MB upload limit.')
        raw=base64.b64decode(payload,validate=True)
        if len(raw)>MAX_UPLOAD_BYTES:raise ImportValidationError('File exceeds the 25 MB limit.')
        # In-memory preview token points to a validated server-side temporary file.
        token=uuid.uuid4().hex
        d=Path(tempfile.gettempdir())/'soc_explorer_uploads'
        d.mkdir(parents=True,exist_ok=True)
        src=d/(token+suffix)
        converted=d/(token+'_converted.zip')
        src.write_bytes(raw)
        chosen,preview=prepare_input(src,converted)
        data=load_data(chosen)
        users,targets=candidates(data)
        if not users:raise ImportValidationError('No usable User objects found. Cannot run account investigations.')
        if not targets and not any(o['type']=='Group' for o in data['objects'].values()):
            raise ImportValidationError('No Group objects found. Cannot choose a meaningful investigation target.')
        with REGISTRY_LOCK:
            # Limit local caches to two pending datasets plus sample / the active one.
            pending=[k for k,v in REGISTRY.items() if v.get('pending')]
            for stale in pending:
                old=REGISTRY.pop(stale,None)
                for key in ('src','converted'):
                    if old and old.get(key):
                        try: old[key].unlink(missing_ok=True)
                        except OSError:pass
            REGISTRY[token]={'data':data,'path':chosen,'label':'Imported: '+Path(filename).name[:100],
                'src':src,'converted':converted,'pending':True,'created':time.time()}
        parts=[html.B('Validation passed — preview only; not loaded yet.'),
               html.P('Format: '+str(preview['format'])+' · Objects: '+str(preview['objects'])+
                      ' · Relationship entries: '+str(preview['relationship_entries'])),
               html.P('Sections: '+', '.join(str(k)+': '+str(v) for k,v in preview.get('sections',{}).items())),
               html.P('Ready to load. The dashboard will refresh with the selected data.',className='hint')]
        return parts,token
    except (ImportValidationError,ValueError,UnicodeError,binascii.Error,OverflowError,OSError,KeyError) as exc:
        return html.Div([html.B('File rejected. '),html.Span(str(exc))]),None

@app.callback(Output('source-refresh','href'),Input('confirm-dataset','n_clicks'),
              Input('restore-dataset','n_clicks'),State('pending-dataset','data'),prevent_initial_call=True)
def activate_dataset(confirm,restore,pending):
    if ctx.triggered_id=='restore-dataset':
        session['active_dataset']='sample'
        return '/?dataset=sample'
    if CLOUD or not pending:return dash.no_update
    with REGISTRY_LOCK:
        entry=REGISTRY.get(pending)
        if entry is None or not entry.get('pending'):return dash.no_update
        entry['pending']=False
    session['active_dataset']=pending
    return '/?dataset='+pending[:12]

@app.callback(Output('accounts','options'),Output('target','options'),Input('domain','value'))
def filter_domain(domain):
 USERS=active_users()
 EXTRA_TARGETS=active_extra_targets()
 if not domain or domain=='ALL':return option(USERS),option(EXTRA_TARGETS)
 return option([(k,o) for k,o in USERS if o['domain'].upper()==domain.upper()]),option([(k,o) for k,o in EXTRA_TARGETS if o['domain'].upper()==domain.upper()])

@app.callback(Output('graph-layout','disabled'),Output('mode-explanation','children'),Input('viz-mode','value'))
def explain_visualization_mode(mode):
    explanations={
     'paths':'ATTACK PATH — Selected accounts and selected target determine the visible routes. Graph layout changes the positions of these same nodes and edges; it does not change the underlying data.',
     'hierarchy':'AD HIERARCHY — Shows parent-child containment (Domain / OU / contained objects) for the chosen domain, not paths to a selected target. Account selection does not filter this organizational tree.',
     'target':'TARGET-CENTERED — Selected focus shows the current investigated paths upstream of the target; Overall sample shows a bounded wider upstream neighborhood. Max hops limits incoming directed distance; only sampled objects are drawn.',
     'explore':'EXPLORATION — Selected focus shows neighbors of the first chosen account. Overall sample expands from up to six highly connected objects by the selected number of hops. Both scopes follow connections in either direction. This is context, not proof of an attack path.'
    }
    return mode!='paths', explanations.get(mode,'')

@app.callback(Output('reach-matrix','figure'),Input('domain','value'),Input('accounts','value'),Input('target','value'),Input('removed-store','data'),Input('matrix-scope','value'),Input('matrix-target-mode','value'))
def update_comparisons(domain,sources,target,removed,scope,target_mode):
 return matrix_figure(domain,sources,removed,scope or 'selected',target,target_mode or 'selected')

@app.callback(Output('matrix-selection-summary','children'),Input('accounts','value'),Input('target','value'),Input('removed-store','data'))
def describe_selection(sources,target,removed):
    sources=(sources or [])[:5]
    if not sources or not target:
        return 'Choose at least one starting account and a target to see reachability.'
    data=active_data()
    graph=graph_after_removal(data,removed)
    flags=[]
    for src in sources:
        if src not in graph or target not in graph:
            flags.append(html.Span(f'{short(src)}: not reachable',className='reach-chip unreachable'))
        elif nx.has_path(graph,src,target):
            steps=nx.shortest_path_length(graph,src,target)
            flags.append(html.Span(f'{short(src)}: {steps} hop'+('s' if steps!=1 else ''),className='reach-chip reachable'))
        else:
            flags.append(html.Span(f'{short(src)}: not reachable',className='reach-chip unreachable'))
    return [html.Strong('To '+short(target)+' · '),*flags]

@app.callback(Output('sim-route','options'),Output('sim-route','value'),
              Input('accounts','value'),Input('target','value'),Input('removed-store','data'))
def select_simulation_route(sources,target,removed):
    if not target or not sources:
        return [],None
    paths=analyze(active_data(),(sources or [])[:5],target,removed)
    options=[]
    for src, routes in paths.items():
        for index,path in enumerate(routes):
            options.append({'label':f"{short(src)} · Route {index+1} · {len(path)-1} hops",
                            'value':f"{src}|||{index}"})
    return options,options[0]['value'] if options else None


@app.callback(Output('simulation-compare','figure'),
              Output('simulation-explanation','children'),
              Output('simulation-impact','children'),
              Output('simulation-account-deltas','children'),
              Output('sim-route-panel','style'),
              Output('simulation-key','style'),
              Output('simulation-account-deltas','style'),
              Input('accounts','value'),Input('target','value'),
              Input('removed-store','data'),Input('sim-route','value'))
def update_simulation_comparison(sources,target,removed,focus):
    data=active_data()
    sources=list(dict.fromkeys(sources or []))[:5]
    fig=comparison_figure(data,sources,target,removed,focus) if removed is not None else go.Figure()
    if removed is None:
        fig.add_annotation(text='Choose a relationship above and select Simulate removal',
                           showarrow=False,font=dict(size=17,color='#4e6680'))
        fig.update_layout(template='plotly_white',height=260,margin=dict(l=15,r=15,t=15,b=15),
                          xaxis=dict(visible=False),yaxis=dict(visible=False))
    results=path_delta(data,sources,target,removed)
    if not results:
        return fig,html.P('Select an account and target.'),[],[],{'display':'none'},{'display':'none'},{'display':'none'}
    rows=[]
    for item in results:
        state=('Route interrupted' if item['interrupted'] else
               'Different shortest route' if item['rerouted'] else
               'Still reachable' if item['after'] else 'Not reachable')
        before=f"{item['before_hops']} hops" if item['before'] else 'No route'
        after=f"{item['after_hops']} hops" if item['after'] else 'No route'
        rows.append(html.Tr([html.Td(short(item['source'])),
           html.Td(before),html.Td(after),html.Td(state)]))
    if removed is None:
        cards=[]
        remaining=[]
        before_count=0
        after_count=0
    else:
        selected=[e for e in data['edges'] if e['record_id'] in removal_ids(removed)]
        record=selected[0]
        pairs={(e['source'],e['target']) for e in selected}
        remaining=[e for e in data['edges'] if e['record_id'] not in removal_ids(removed)
                   and (e['source'],e['target']) in pairs and e['relation'] in TRAVERSABLE]
        before_count=sum(x['before'] for x in results)
        after_count=sum(x['after'] for x in results)
        before_routes=analyze(data,sources,target,None,max_paths=3) if target else {}
        after_routes=analyze(data,sources,target,removed,max_paths=3) if target else {}
        changed_routes=before_routes!=after_routes
        if before_count>0 and after_count==0:
            outcome='Access interrupted'
        elif after_count<before_count:
            outcome='Some access interrupted'
        elif remaining:
            outcome='Some connections still supported' if len(pairs)>1 else 'Connection still supported'
        elif changed_routes:
            outcome='Alternative route remains'
        elif before_count>0:
            outcome='Selected paths unchanged'
        else:
            outcome='No selected route to target'
        tone='good' if before_count>after_count else 'warning'
        remaining_summary=', '.join(
            f"{e['relation']} #{e['record_id']}" for e in remaining[:4])
        if len(remaining)>4:
            remaining_summary+=f" · +{len(remaining)-4} more"
        original_records=len(remaining)+1
        capability_note=('Broad control remains' if any(e['relation']=='GenericAll' for e in remaining)
            else 'Same permission remains' if any(e['relation']==record['relation'] for e in remaining)
            else 'Powerful rights remain' if any(e['relation'] in {
                'WriteDacl','WriteOwner','Owns','AddMember','ForceChangePassword',
                'AllExtendedRights','DCSync','GetChangesAll','AllowedToAct',
                'AddKeyCredentialLink','AdminTo'} for e in remaining)
            else 'Other access remains' if remaining else 'Connection removed')
        reachability_note=('Target access reduced' if after_count<before_count
                           else 'Target still reachable' if after_count else 'Target unreachable')
        changed_count=sum(x['rerouted'] for x in results)
        interrupted_count=sum(x['interrupted'] for x in results)
        impact_note=(f'{interrupted_count} interrupted' if interrupted_count else
                     f'{changed_count} rerouted' if changed_count else 'Paths unchanged')
        cards=[html.Div([
            html.Span('●',className='verdict-symbol'),
            html.Span(outcome,className='simulation-verdict-title'),
            html.Span('◆ '+capability_note if remaining else '✕ Connection(s) removed',
                      className='verdict-capability'),
            html.Span(f'{before_count} → {after_count} · {len(selected)} record(s) · {impact_note}',
                      className='verdict-reachability',title=reachability_note)
          ],className='simulation-verdict visual-verdict impact-'+tone)]

    changes=[]
    for item in (results if removed is not None and len(results)>1 else []):
        was='●' if item['before'] else '○'
        now='●' if item['after'] else '○'
        outcome=('Lost route' if item['interrupted'] else
                 'Rerouted' if item['rerouted'] else
                 'Still reachable' if item['after'] else 'Not reachable')
        tone='lost' if item['interrupted'] else 'shifted' if item['rerouted'] else 'kept' if item['after'] else 'none'
        changes.append(html.Div([
            html.B(short(item['source']),className='delta-account'),
            html.Span(was,className='delta-dot'+(' active' if item['before'] else '')),
            html.Span('→',className='delta-arrow'),
            html.Span(now,className='delta-dot'+(' '+tone if item['after'] else ' absent')),
            html.Span(outcome,className='delta-result')
          ],className='delta-row delta-'+tone))
    details=[html.Table([html.Thead(html.Tr([html.Th('Account'),html.Th('Before'),
                html.Th('After'),html.Th('Result')])),html.Tbody(rows)],className='comparison-table'),
             html.P('Only selected routes are drawn; reachability uses the complete modeled graph.',className='hint')]
    shown=removed is not None
    has_routes=any(x['after'] for x in results)
    # The account-by-account breakdown belongs in the existing expandable details.
    # Showing it alongside the visual repeats the same reachability result.
    return fig,details,cards,[],({'display':'block'} if shown and has_routes else {'display':'none'}),({'display':'flex'} if shown else {'display':'none'}),{'display':'none'}

@app.callback(Output('account-button-grid','children'), Input('domain','value'), Input('accounts','value'), Input('account-search','value'))
def account_button_view(domain, selected, query):
    selected=set(selected or [])
    query=(query or '').strip().casefold()
    rows=scoped_accounts(domain)
    # Show the ranked reachable accounts together with any selected identities.
    if query:
        ordered=[m for m in rows if query in name(m['id']).casefold() or query in str(active_data()['objects'].get(m['id'],{}).get('domain','')).casefold()]
        ordered=ordered[:60]
    else:
        ranked=[m for m in rows if m['targets']>0][:12]
        ranked_ids={m['id'] for m in ranked}
        ordered=ranked+[m for m in rows if m['id'] in selected and m['id'] not in ranked_ids]
    if not ordered:
        return html.Div('No matching accounts in this domain.',className='account-picker-empty')
    visible_counts=collections.Counter(name(m['id']).split('@')[0].upper() for m in ordered)
    return [html.Button([
        html.Span([html.Span('●',className='account-dot'),
                   html.Span([
                       html.Span(name(m['id']).split('@')[0],className='account-name'),
                       html.Span(
                           str(active_data()['objects'].get(m['id'],{}).get('domain') or
                               (name(m['id']).split('@',1)[1] if '@' in name(m['id']) else 'Unknown domain')),
                           className='account-domain')
                           if visible_counts[name(m['id']).split('@')[0].upper()]>1 else None
                   ],className='account-identity')],className='account-button-name'),
        html.Span(str(m['targets']),className='account-target-count',title='High-value targets reachable')
      ],id={'type':'account-chip','account':m['id']},n_clicks=0,
        className='account-chip'+(' is-selected' if m['id'] in selected else ''),
        title=name(m['id'])+' · '+str(m['targets'])+' reachable high-value targets') for m in ordered]

@app.callback(Output('accounts','value'),Output('target','value'),Output('main-view','value'),
 Input('reach-matrix','clickData'),
 Input({'type':'account-chip','account':dash.ALL},'n_clicks'),
 State('accounts','value'),State('target','value'),State('main-view','value'),State('removed-store','data'),prevent_initial_call=True)
def linked_select(matrix_click,chip_clicks,accounts,target,current_view,removed):
    # Clicking a reachable matrix cell opens the corresponding account-to-target network.
    if isinstance(ctx.triggered_id,dict) and ctx.triggered_id.get('type')=='account-chip':
        uid=ctx.triggered_id['account']
        current=list(accounts or [])
        if uid in current:
            return [a for a in current if a!=uid],dash.no_update,dash.no_update
        return ([uid]+current)[:5],dash.no_update,dash.no_update
    if ctx.triggered_id=='reach-matrix' and matrix_click:
        item=matrix_click['points'][0].get('customdata')
        if isinstance(item,str) and '|||' in item:
            uid,tid=item.split('|||',1)
            # Unreachable cells have no attack path to display.
            if not nx.has_path(graph_after_removal(active_data(),removed),uid,tid):
                return dash.no_update,dash.no_update,dash.no_update
            return [uid],tid,'network-view'
    return dash.no_update,dash.no_update,dash.no_update

@app.callback(Output('community-overview','elements'),Output('community-select','options'),Output('community-select','value'),Output('community-caption','children'),Input('domain','value'),Input('community-overview','tapNodeData'))
def update_community_overview(domain,tapped):
    elements,options,caption=community_overview(active_data(),domain or 'ALL')
    valid={o['value'] for o in options}
    value=tapped.get('id') if ctx.triggered_id=='community-overview' and tapped else None
    return elements,options,value if value in valid else (options[0]['value'] if options else None),caption

@app.callback(Output('community-detail','elements'),Output('community-account','options'),Output('community-connectors','children'),Output('community-detail-caption','children'),Output('community-account','value'),Input('domain','value'),Input('community-select','value'),Input('community-hops','value'))
def update_community_detail(domain,selected,hops):
    elements,users,rows,caption=community_extract(active_data(),domain or 'ALL',selected,hops)
    return elements,users,html.Ul([html.Li(f'{name} · {count} other communities · {degree} neighbors') for name,count,degree in rows[:15]]) if rows else 'No cross-community connectors.',caption,None

@app.callback(Output('community-evidence','children'),Input('community-detail','tapNodeData'),Input('community-detail','tapEdgeData'))
def community_evidence(node,edge):
    if ctx.triggered_prop_ids and 'community-detail.tapEdgeData' in ctx.triggered_prop_ids and edge:
        return f"Relationship records: "+', '.join(f"{r['relation']} #{r['record_id']}" for r in edge.get('record_details',[]))
    if node:return f"{node.get('full')} · {node.get('kind')} · Community {node.get('community')} · connects to {node.get('connector',0)} other communities"
    return 'Click a member or relationship for details.'

@app.callback(Output('accounts','value',allow_duplicate=True),Output('main-view','value',allow_duplicate=True),Output('viz-mode','value',allow_duplicate=True),Input('community-investigate','n_clicks'),State('community-account','value'),prevent_initial_call=True)
def investigate_community_member(clicks,account):
    if clicks and account in {uid for uid,_ in active_users()}:return [account],'network-view','paths'
    return dash.no_update,dash.no_update,dash.no_update

@app.callback(Output('remove','disabled'),Input('remove-edge','value'))
def simulation_button_disabled(record_id):
    return not removal_ids(record_id)


@app.callback(Output('removed-store','data'),Input('remove','n_clicks'),Input('reset','n_clicks'),
 Input('accounts','value'),Input('target','value'),State('remove-edge','value'),prevent_initial_call=True)
def change_removed(_a,_b,_accounts,_target,edge):
    if ctx.triggered_id in ('reset','accounts','target'):return None
    if ctx.triggered_id=='remove':return (sorted(removal_ids(edge)) if isinstance(edge,list) else int(edge)) if removal_ids(edge) else dash.no_update
    return dash.no_update

@app.callback(Output('remove-edge','options'),
    Input('record-source','value'),Input('remove-edge','search_value'),
    Input('accounts','value'),Input('target','value'),Input('domain','value'),
    State('remove-edge','value'))
def record_choices(mode,query,sources,target,domain,chosen):
    data=active_data()
    if mode!='all':
        baseline=analyze(data,(sources or [])[:5],target,None) if target else {}
        return simulation_record_options(data,baseline,short,max_records=220)
    term=(query or '').strip().casefold().lstrip('#')
    if not term:
        samples=[e for e in data['edges'] if e['relation'] in TRAVERSABLE][:30]
        for idx in sorted(removal_ids(chosen)):
            if 0<=idx<len(data['edges']):
                existing=data['edges'][idx]
                if existing not in samples:samples.insert(0,existing)
        return [{'label':f"{short(e['source'])} → {short(e['target'])} · {e['relation']} · record #{e['record_id']}",
                 'value':e['record_id']} for e in samples]
    result=[]
    tokens=term.split()
    for e in data['edges']:
        if e['relation'] not in TRAVERSABLE:continue
        source=short(e['source'])
        dest=short(e['target'])
        searchable=f"{name(e['source'])} {name(e['target'])} {e['relation']} record #{e['record_id']}".casefold()
        if all(t in searchable for t in tokens) or term.replace(' ','') in searchable.replace(' ',''):
            result.append({'label':f"{source} → {dest} · {e['relation']} · record #{e['record_id']}",
                           'value':e['record_id']})
            if len(result)>=100:break
    for idx in sorted(removal_ids(chosen)):
        if 0<=idx<len(data['edges']) and all(item['value']!=idx for item in result):
            e=data['edges'][idx]
            result.insert(0,{'label':f"{short(e['source'])} → {short(e['target'])} · {e['relation']} · record #{e['record_id']}",
                             'value':e['record_id']})
    return result


@app.callback(Output('remove-edge','value'),Input('remove-edge','options'),State('remove-edge','value'),prevent_initial_call=True)
def clear_invalid_record(options,value):
    valid={opt['value'] for opt in options or []}
    return [v for v in (value or []) if v in valid] if isinstance(value,list) else (value if value in valid else None)

@app.callback(Output('network','elements'),Output('network','layout'),Output('analysis','children'),Output('walkthrough','children'),Output('reached','children'),Output('graph-caption','children'),Output('sim-status','children'),Input('accounts','value'),Input('target','value'),Input('graph-layout','value'),Input('removed-store','data'),Input('viz-mode','value'),Input('domain','value'),Input('max-hops','value'),
 Input('graph-scope','value'))
def redraw(sources,target,chosen,removed,mode,domain,hops,graph_scope='focus'):
 DATA=active_data()
 ORG_GRAPH=active_org_graph()
 USER_IDS,TARGET_IDS=active_ids()
 sources=(sources or [])[:5]
 paths=analyze(DATA,sources,target,removed) if target else {}
 elements,usage=layout_elements(paths,sources,target,chosen,removed)
 if mode=='hierarchy':
  elements,caption_override=hierarchy(DATA,ORG_GRAPH,domain)
 elif mode=='target':
  if graph_scope=='overall':
   elements,caption_override=target_radius(DATA,target,domain,hops)
  else:
   focus_nodes={target} if target else set()
   for routes in paths.values():
    for route in routes: focus_nodes.update(route)
   elements,caption_override=target_radius(DATA,target,domain,hops,allowed_nodes=focus_nodes)
 elif mode=='explore':
  if graph_scope=='overall':
   elements,caption_override=explore_overview(DATA,domain,hops)
  else:
   elements,caption_override=explore(DATA,sources[0] if sources else None,domain,hops)
 else:caption_override=None
 path_elements,_=layout_elements(paths,sources,target,'preset',removed=None)
 selected_links={(e['data']['source'],e['data']['target']):e['data']['relation']
                 for e in path_elements if 'source' in e['data']}
 displayed_links={(e['data']['source'],e['data']['target']) for e in elements if 'source' in e['data']}

 reachable=sum(bool(pp) for pp in paths.values())
 cards=[];steps=[]
 for src,ps in paths.items():
  cards.append(html.Div([html.B(short(src)),html.Span((f'{len(ps)} routes · shortest {len(ps[0])-1} links') if ps else 'No displayed route')],className='path-item'))
  if ps:
   chain=ps[0]
   step_items=[]
   for i,n in enumerate(chain):
    if i==0: step_items.append(html.Li([html.B(short(n)),html.Small('Starting identity')]))
    else:
     edge=selected_links.get((chain[i-1],n),'Relationship')
     step_items.append(html.Li([html.B(short(n)),html.Small(f'Via {edge} · {GUIDE.get(edge,(edge,"Review this relationship."))[1]}')]))
   steps.append(html.Div([html.H4(short(src)),html.Ol(step_items,className='steps')],className='walk-group'))
 stats=f'{reachable}/{len(sources)}'
 caption=caption_override or f'{len([e for e in elements if "source" not in e["data"]])} displayed nodes · {len(displayed_links)} displayed connections · {sum(v>1 for v in usage.values())} shared intermediate nodes'
 impact=simulation_impact(DATA,USER_IDS,TARGET_IDS,removed)
 if removed is not None:
  sim=(f"Excluded {len(removal_ids(removed))} selected record(s). "
       f"Reachable account-target pairs: {impact['before_pairs']} → {impact['after_pairs']} "
       f"(change: -{impact['lost_pairs']}; affected accounts: {impact['affected_accounts']}). "
       + ('NO REACHABILITY CHANGE: another modeled connection or route may remain. ' if impact['lost_pairs']==0 else 'REACHABILITY REDUCED: inspect which accounts lost access below. ')
       + 'Review the remaining routes.')
 else:
  sim=f"Baseline: {impact['before_pairs']} reachable account-target pairs. Select records to explore changes."
 display_layout=({'name':'breadthfirst','directed':True,'fit':True,'padding':35,'spacingFactor':1.35,'animate':False} if mode=='hierarchy' else {'name':'preset','fit':True,'padding':55,'animate':False} if mode=='target' else {'name':'cose','fit':True,'padding':50,'animate':False,'nodeRepulsion':90000,'idealEdgeLength':95} if mode=='explore' else {'name':chosen or 'preset','fit':True,'padding':40,'spacingFactor':1.3,'directed':True,'animate':False})
 return elements,display_layout,cards,steps or 'Choose an account with a route.',stats,caption,sim


@app.callback(Output('node-focus-store','data'),Input('network','tapNodeData'),
 Input('clear-highlight','n_clicks'),Input('network','elements'),prevent_initial_call=True)
def remember_node_focus(tapped,clear,elements):
    if ctx.triggered_id=='clear-highlight' or 'network.elements' in ctx.triggered_prop_ids:return None
    return tapped.get('id') if tapped else None

@app.callback(Output('permission-definition','children'),Input('permission-select','value'))
def permission_definition(permission):
    if not permission:
        return html.P('Find a right or relationship, see what it means, and read simple examples.',className='hint')
    item=entry(permission,active_data())
    if item['status']=='needs_definition':
        return [html.H4(permission),
                html.P('Found in this dataset · Meaning not verified',className='permission-unverified'),
                html.P(item['meaning']),
                html.P('This name is added to the dictionary automatically for this dataset.'),
                html.P('Check the exporting tool’s documentation or the directory owner before assigning a meaning.')]
    return [html.H4(f"{permission} · {item['title']}"),
            html.Div([html.B('In simple words'),html.P(item['meaning'])]),
            html.Div([html.B('Everyday examples'),
                      html.Ul([html.Li(example) for example in item['examples']])]),
            html.Div([html.B('Who normally needs this?'),html.P(item['who'])]),
            html.P('Rights depend on the object and its configuration; examples are illustrative.',className='hint'),
            html.Div([html.B('Reference material'),
                      html.Ul([html.Li(html.A(title,href=url,target='_blank',rel='noopener noreferrer'))
                               for title,url in SOURCES.items()])],className='permission-sources')]

@app.callback(Output('network','stylesheet'),
 Input('node-focus-store','data'),Input('network','elements'),
 Input('edge-label-size','value'),Input('node-size','value'))
def highlight_neighbors(focus,elements,label_size,node_size):
    import copy
    styles=copy.deepcopy(STYLE)
    node_size=int(node_size or 34)
    label_size=int(label_size or 15)
    # Individual styles preserve node-type colors and the selected focus.
    styles.extend([
      {'selector':'node','style':{'width':node_size,'height':node_size,
          'font-size':max(11,round(node_size*.38)),'text-margin-y':max(7,round(node_size*.25)),
          'text-max-width':max(100,node_size*3),'border-width':2}},
      {'selector':'.source','style':{'width':node_size+3,'height':node_size+3,'border-width':3}},
      {'selector':'.target','style':{'width':node_size+9,'height':node_size+9,
          'font-size':max(11,round(node_size*.38))}},
      {'selector':'.shared','style':{'width':node_size+5,'height':node_size+5,'border-width':4}},
      {'selector':'node[kind="Domain"]','style':{'width':round(node_size*1.4),
          'height':round(node_size*.9)}},
      {'selector':'node[kind="Ou"]','style':{'width':round(node_size*1.25),
          'height':round(node_size*.85)}},
      {'selector':'edge','style':{'font-size':label_size,'font-weight':600,
          'color':'#1c3045','text-background-opacity':1,
          'text-background-padding':max(2,round(label_size*.23)),
          'text-background-color':'#fff'}}
    ])
    if not focus:return styles
    neighbors={focus};adjacent_edges=set()
    for item in elements or []:
        d=item.get('data',{})
        if 'source' in d and (d['source']==focus or d['target']==focus):
            neighbors.update((d['source'],d['target']));adjacent_edges.add(d['id'])
    extras=[]
    for elem in elements or []:
        d=elem.get('data',{});eid=d.get('id')
        if not focus:continue
        if 'source' in d:
            style=({'opacity':1,'line-color':'#d99022',
                    'target-arrow-color':'#d99022','width':5,'text-opacity':1}
                   if eid in adjacent_edges else {'opacity':.10,'text-opacity':0})
        else:
            style=({'opacity':1,'border-color':'#d99022','border-width':5}
                   if eid in neighbors else {'opacity':.10,'text-opacity':.04})
        extras.append({'selector':'[id = "'+str(eid).replace('"','')+'"]','style':style})
    return styles+extras

def edge_evidence_card(edge):
    """Summarize every distinct bundled permission and the exact record IDs."""
    if not edge or 'relation' not in edge:
        return []
    records=edge.get('record_details') or [{'relation':r,'record_id':None}
                                            for r in edge.get('relations',[])]
    grouped=collections.defaultdict(list)
    for item in records:
        grouped[str(item['relation'])].append(item.get('record_id'))
    lines=[html.Div([
        html.B(relation),
        html.Span(' · '+', '.join(f"#{rid}" for rid in ids if rid is not None)
                  if any(rid is not None for rid in ids) else '')
    ],className='edge-hover-record') for relation,ids in grouped.items()]
    return [html.B('Bundled permission records',className='edge-hover-heading'),
            html.Div(lines,className='edge-hover-list')]

def changed_connection_evidence(data,removed):
    """Permission evidence for the two objects touched by a simulated record exclusion."""
    if removed is None:return []
    selected=[e for e in data['edges'] if e['record_id'] in removal_ids(removed)]
    pairs={(e['source'],e['target']) for e in selected}
    names=lambda n: data['objects'].get(n,{}).get('name',n)
    evidence=[]
    for a,b in sorted(pairs):
        excluded=[e for e in selected if (e['source'],e['target'])==(a,b)]
        remaining=[r for r in data['edges'] if (r['source'],r['target'])==(a,b)
                   and r['record_id'] not in removal_ids(removed) and r['relation'] in TRAVERSABLE]
        evidence.extend([html.B(f"{names(a)} → {names(b)}"),
            html.Div('Excluded: '+', '.join(f"{e['relation']} · #{e['record_id']}" for e in excluded)),
            html.Div('Remaining: '+(', '.join(f"{r['relation']} #{r['record_id']}" for r in remaining)
                     if remaining else 'No supporting records on this connection')),
            html.Div(permission_impact_summary(excluded[0],remaining),className='evidence-impact-note')])
    return evidence


@app.callback(Output('simulation-click-evidence','children'),
              Output('simulation-click-evidence','style'),
              Input('simulation-compare','clickData'),Input('removed-store','data'))
def click_changed_connection(click_data,removed):
    if removed is None or not click_data or not click_data.get('points'):
        return [],{'display':'none'}
    point=click_data['points'][0]
    if point.get('customdata')!='changed':
        return [],{'display':'none'}
    return changed_connection_evidence(active_data(),removed),{'display':'block'}

@app.callback(Output('edge-hover-card','children'),Output('edge-hover-card','style'),
              Input('network','mouseoverEdgeData'),Input('network','tapEdgeData'),
              Input('network','mouseoverNodeData'),Input('network','tapNodeData'))
def edge_hover_card(hover_edge,tap_edge,hover_node,tap_node):
    changed=ctx.triggered_prop_ids
    # Tapping an edge is a reliable alternative to pointer hover.
    if 'network.tapEdgeData' in changed and tap_edge:
        edge=tap_edge
    elif 'network.mouseoverEdgeData' in changed and hover_edge:
        edge=hover_edge
    else:
        return [],{'display':'none'}
    card=edge_evidence_card(edge)
    return (card,{'display':'block'}) if card else ([],{'display':'none'})

@app.callback(Output('details','children'),Input('network','mouseoverNodeData'),Input('network','mouseoverEdgeData'),Input('network','tapNodeData'),Input('network','tapEdgeData'))
def details(node,edge,tap,tap_edge):
 d = tap_edge if ctx.triggered_id=='network.tapEdgeData' else edge if ctx.triggered_id=='network.mouseoverEdgeData' else tap if ctx.triggered_id=='network.tapNodeData' else node
 if not d:d=tap_edge or tap or edge or node
 if not d:return 'Hover over a circle or link to see what it represents.'
 if 'relation' in d:
  relations=d.get('relations') or [d['relation']]
  evidence=d.get('record_details') or [{'relation':r,'record_id':None} for r in relations]
  items=[html.Div([
      html.B(str(item['relation'])+(f" · #{item['record_id']}" if item.get('record_id') is not None else '')),
      html.Small(' · '+GUIDE.get(item['relation'],(item['relation'],'Check in context.'))[1])
    ]) for item in evidence[:14]]
  if len(evidence)>14:
   items.append(html.Small(f"+{len(evidence)-14} more records"))
  return [html.Div('RELATIONSHIP RECORDS',className='kicker'),
          html.H3(str(d.get('record_count',len(relations)))+' record(s)'),
          html.Div('Review powerful permission' if d.get('review') else 'Membership / relationship',
                   className='info-pill'),
          html.Div([html.B('From: '),short(d['source'])]),
          html.Div([html.B('To: '),short(d['target'])]),
          html.Div(items,className='relationship-records'),
          html.P('Amber marks a permission for review.',className='hint')]
 return [html.Div(d.get('kind','OBJECT').upper(),className='kicker'),html.H3(d.get('full',d.get('label',''))),html.P('Domain: '+str(d.get('domain',''))),html.P(d.get('description') or 'No description provided in the loaded dataset.'),html.Div(f"Used by {d.get('shared',0)} displayed path(s)",className='info-pill')]

def _check_simulation_at_startup():
    from simulation_qa import verify_simulation
    sources,target,record_id=verify_simulation(BASE_DATA)
    if simulation_button_disabled(record_id):
        raise RuntimeError('Simulation QA: valid record incorrectly disables simulation')
    output=update_simulation_comparison(sources,target,record_id,None)
    if len(output)!=7 or not output[2] or output[5].get('display')!='flex':
        raise RuntimeError('Simulation QA: simulated comparison did not render its outcome')
    verdict=output[2][0]
    if not any(getattr(item,'className','')=='verdict-capability' for item in verdict.children):
        raise RuntimeError('Simulation QA: residual permission indicator is missing')
    if not any(getattr(item,'className','')=='verdict-reachability' for item in verdict.children):
        raise RuntimeError('Simulation QA: target reachability indicator is missing')

    baseline=update_simulation_comparison(sources,target,None,None)
    if baseline[2] or baseline[5].get('display')!='none':
        raise RuntimeError('Simulation QA: restore did not clear the simulated outcome')
    print('Simulation startup QA passed',flush=True)


if os.environ.get('SOC_SKIP_STARTUP_QA')!='1':
    _check_simulation_at_startup()


if __name__ == '__main__':
    app.run(
        debug=os.environ.get('DASH_DEBUG','0')=='1',
        host='127.0.0.1' if not CLOUD else '0.0.0.0',
        port=int(os.environ.get('PORT','8050')),
        dev_tools_hot_reload=os.environ.get('DASH_DEBUG','0')=='1',
        dev_tools_ui=False,
        dev_tools_props_check=False
    )