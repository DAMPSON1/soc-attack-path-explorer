"""Graph-based simulation selectors, independent from chart layout or visibility."""
from data_engine import TRAVERSABLE


def simulation_record_options(data, paths, label, max_records=220):
    """List actual traversable relationship records on selected account-to-target routes.

    Crucially, hierarchy/radial/exploration display modes never affect the list.
    Every record is returned, including parallel records with the same endpoints.
    """
    pairs={(a,b) for group in paths.values() for path in group for a,b in zip(path,path[1:])}
    result=[]
    for e in data['edges']:
        if (e['source'],e['target']) not in pairs or e['relation'] not in TRAVERSABLE:
            continue
        result.append({'label':f"{label(e['source'])} → {label(e['target'])} · {e['relation']} · record {e['record_id']}",
                       'value':e['record_id']})
        if len(result)>=max_records:break
    return result
