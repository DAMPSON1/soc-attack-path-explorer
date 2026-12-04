"""Lightweight startup checks for the sample-dataset simulation pipeline."""
import networkx as nx
from data_engine import candidates, analyze, graph_after_removal
from investigation_options import simulation_record_options
from simulation_views import comparison_figure, path_delta


def verify_simulation(data):
    users, targets = candidates(data)
    if not users or not targets:
        raise RuntimeError("Simulation QA: no users or high-value targets in sample data")
    target = targets[0][0]
    sources = [uid for uid, _ in users if nx.has_path(data["graph"], uid, target)][:5]
    if not sources:
        raise RuntimeError("Simulation QA: no reachable starting accounts")
    baseline = analyze(data, sources, target)
    choices = simulation_record_options(
        data, baseline, lambda obj_id: data["objects"][obj_id]["name"].split("@")[0]
    )
    if not choices:
        raise RuntimeError("Simulation QA: no removable relationship records")
    record_id = choices[0]["value"]
    modified = graph_after_removal(data, record_id)
    original = data["graph"]
    if modified is original:
        raise RuntimeError("Simulation QA: record removal did not create a simulated graph")
    if set(graph_after_removal(data, None).edges()) != set(original.edges()):
        raise RuntimeError("Simulation QA: restore does not reproduce the original graph")
    if len(path_delta(data, sources, target, record_id)) != len(sources):
        raise RuntimeError("Simulation QA: selected accounts were omitted")
    fig = comparison_figure(data, sources, target, record_id)
    if not fig.data:
        raise RuntimeError("Simulation QA: before/after graph is empty")
    # Verify Plotly hover identifies the exact parallel relationship left intact.
    synthetic={
        'objects':{'u':{'name':'BM'},'g':{'name':'Administrators'},
                   't':{'name':'Domain Admins'}},
        'edges':[
            {'source':'u','target':'g','relation':'MemberOf','record_id':0},
            {'source':'g','target':'t','relation':'WriteDacl','record_id':1},
            {'source':'g','target':'t','relation':'GenericAll','record_id':2}],
        'graph':nx.DiGraph([('u','g'),('g','t')])
    }
    hover_fig=comparison_figure(synthetic,['u'],'t',1)
    hover_text=' '.join(str(getattr(trace,'hovertemplate',''))
                        for trace in hover_fig.data)
    if 'Still supporting this connection:' not in hover_text or 'GenericAll · record #2' not in hover_text:
        raise RuntimeError('Simulation QA: surviving record missing from hover tooltip')
    return sources, target, record_id
