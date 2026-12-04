"""End-to-end callback-level simulation regression checks using the sample dataset."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import networkx as nx

import app as dashboard
from data_engine import TRAVERSABLE, graph_after_removal, analyze
from simulation_views import comparison_figure, path_delta


class SimulationWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=dashboard.active_data()
        users,targets=dashboard.candidates(cls.data)
        cls.target=targets[0][0]
        cls.sources=[uid for uid,_ in users if nx.has_path(cls.data['graph'],uid,cls.target)][:3]
        assert cls.sources, "Sample dataset must contain a reachable user"

    def test_choose_record_simulate_and_restore(self):
        choices=dashboard.record_choices('paths','',self.sources,self.target,'ALL',None)
        self.assertTrue(choices, "Expected at least one actual record on the selected routes")
        rec_id=choices[0]['value']
        self.assertTrue(dashboard.simulation_button_disabled(None))
        self.assertFalse(dashboard.simulation_button_disabled(rec_id))
        with patch.object(dashboard,'ctx',SimpleNamespace(triggered_id='remove')):
            selected=dashboard.change_removed(1,0,self.sources,self.target,rec_id)
        self.assertEqual(selected,rec_id)
        modified=graph_after_removal(self.data,selected)
        self.assertTrue(isinstance(modified,nx.DiGraph))
        fig,details,impact,delta,route_style,key_style,delta_style=dashboard.update_simulation_comparison(
            self.sources,self.target,selected,None)
        self.assertGreater(len(fig.data),0)
        self.assertEqual(len(impact),1)
        self.assertEqual(route_style['display'],'block' if any(x['after'] for x in path_delta(
            self.data,self.sources,self.target,selected)) else 'none')
        self.assertEqual(key_style['display'],'flex')
        self.assertIsNotNone(details)
        with patch.object(dashboard,'ctx',SimpleNamespace(triggered_id='reset')):
            restored=dashboard.change_removed(1,1,self.sources,self.target,rec_id)
        self.assertIsNone(restored)
        baseline=graph_after_removal(self.data,restored)
        self.assertEqual(set(baseline.edges()),set(self.data['graph'].edges()))
        fig,details,impact,delta,route_style,key_style,delta_style=dashboard.update_simulation_comparison(
            self.sources,self.target,restored,None)
        self.assertEqual(impact,[])
        self.assertEqual(key_style['display'],'none')
        self.assertEqual(route_style['display'],'none')

    def test_direct_record_search_and_parallel_record_removal(self):
        rec=next(e for e in self.data['edges'] if e['relation'] in TRAVERSABLE)
        matches=dashboard.record_choices('all',str(rec['record_id']),self.sources,self.target,'ALL',None)
        self.assertTrue(any(x['value']==rec['record_id'] for x in matches))
        by_pair={}
        for r in self.data['edges']:
            if r['relation'] in TRAVERSABLE:
                by_pair.setdefault((r['source'],r['target']),[]).append(r)
        duplicates=next(v for v in by_pair.values() if len(v)>1)
        rec_id=duplicates[0]['record_id']
        after=graph_after_removal(self.data,rec_id)
        self.assertTrue(after.has_edge(duplicates[0]['source'],duplicates[0]['target']))
        result=dashboard.update_simulation_comparison(self.sources,self.target,rec_id,None)
        self.assertEqual(len(result),7)
        self.assertTrue(result[2])

    def test_five_account_selection_is_not_truncated(self):
        users,_=dashboard.candidates(self.data)
        selected=[uid for uid,_ in users if nx.has_path(self.data['graph'],uid,self.target)][:5]
        if len(selected)<5:
            self.skipTest('Sample dataset does not have five reachable accounts')
        records=dashboard.record_choices('paths','',selected,self.target,'ALL',None)
        self.assertTrue(records)
        rec_id=records[0]['value']
        result=dashboard.update_simulation_comparison(selected,self.target,rec_id,None)
        self.assertEqual(len(result),7)
        # Five per-account outcomes must remain available in expandable details,
        # without duplicating them as prominent cards below the visual.
        detail_table=result[1][0]
        self.assertEqual(len(detail_table.children[1].children),5)
        self.assertEqual(result[3],[])
        self.assertEqual(len(path_delta(self.data,selected,self.target,rec_id)),5)
        choices,_=dashboard.select_simulation_route(selected,self.target,rec_id)
        self.assertTrue(choices)
        self.assertGreater(len(comparison_figure(self.data,selected,self.target,rec_id).data),0)

    def test_simulation_has_compact_visual_result(self):
        by_pair={}
        for record in self.data['edges']:
            if record['relation'] in TRAVERSABLE:
                by_pair.setdefault((record['source'],record['target']),[]).append(record)
        multiple=next(records for records in by_pair.values() if len(records)>1)
        selected=multiple[0]['record_id']
        result=dashboard.update_simulation_comparison(self.sources,self.target,selected,None)
        verdict=result[2][0]
        self.assertIn('visual-verdict',verdict.className)
        classes=[getattr(child,'className','') for child in verdict.children]
        self.assertIn('verdict-capability',classes)
        self.assertIn('verdict-reachability',classes)
        self.assertNotIn('exposure-comparison',classes)

    def test_simulation_labels_only_key_nodes(self):
        figure=comparison_figure(self.data,self.sources,self.target,None)
        label_traces=[t for t in figure.data if t.mode=='markers+text' and t.text is not None
                      and len(t.text)>1]
        self.assertGreaterEqual(len(label_traces),2)
        for trace in label_traces:
            self.assertLessEqual(sum(bool(t) for t in trace.text),len(self.sources)+1)

    def test_simulation_labels_changed_endpoints_only_in_after_panel(self):
        choices=dashboard.record_choices('paths','',self.sources,self.target,'ALL',None)
        self.assertTrue(choices)
        record=self.data['edges'][choices[0]['value']]
        fig=comparison_figure(self.data,self.sources,self.target,record['record_id'])
        traces=[t for t in fig.data if t.mode=='markers+text' and t.text is not None
                and len(t.text)>1]
        self.assertEqual(len(traces),2)
        self.assertLessEqual(sum(bool(x) for x in traces[0].text),len(self.sources)+1)
        self.assertLessEqual(sum(bool(x) for x in traces[1].text),len(self.sources)+3)

    def test_duplicate_names_get_domain_subtitles(self):
        # The live dataset includes short names that occur in multiple domains.
        rows=dashboard.scoped_accounts('ALL')
        duplicates={}
        for row in rows:
            label=dashboard.name(row['id']).split('@')[0].upper()
            duplicates.setdefault(label,[]).append(row)
        collision=next((members for members in duplicates.values()
                        if len(members)>1),None)
        if collision is None:
            self.skipTest('No cross-domain duplicate names in sample dataset')
        term=dashboard.name(collision[0]['id']).split('@')[0]
        chips=dashboard.account_button_view('ALL',[],term)
        self.assertGreaterEqual(len(chips),2)
        subtitles=[chip.children[0].children[1].children[1]
                   for chip in chips
                   if chip.children[0].children[1].children[1] is not None]
        self.assertGreaterEqual(len(subtitles),2)

    def test_permission_hover_explains_capability_without_false_risk_claim(self):
        from simulation_views import permission_impact_summary
        removed={'relation':'WriteDacl'}
        remaining=[{'relation':'GenericAll','record_id':2}]
        message=permission_impact_summary(removed,remaining)
        self.assertIn('change access permissions',message)
        self.assertIn('GenericAll still grants broad object control',message)
        self.assertNotIn('Risk reduced',message)
        self.assertIn('Capability remains',permission_impact_summary(
            removed,[{'relation':'WriteDacl','record_id':3}]))

    def test_dotted_connection_reports_exact_surviving_record(self):
        data={
            'objects':{'u':{'name':'BM'},'g':{'name':'Administrators'},
                       't':{'name':'Domain Admins'}},
            'edges':[
                {'source':'u','target':'g','relation':'MemberOf','record_id':0},
                {'source':'g','target':'t','relation':'WriteDacl','record_id':1},
                {'source':'g','target':'t','relation':'GenericAll','record_id':2}
            ],
            'graph':nx.DiGraph([('u','g'),('g','t')])
        }
        figure=comparison_figure(data,['u'],'t',1)
        tooltips=[str(getattr(trace,'hovertemplate','')) for trace in figure.data]
        matching=[message for message in tooltips
                  if 'Still supporting this connection' in message]
        self.assertTrue(matching, 'Dotted connection needs an accessible hover hotspot')
        self.assertIn('GenericAll · record #2',matching[-1])
        self.assertIn('Excluded: WriteDacl · record #1',matching[-1])
        self.assertFalse(any('WriteDacl · record #1' in message.split(
            'Still supporting this connection:')[-1] for message in matching))

    def test_interrupted_route_when_unique_connection_removed(self):
        data={'objects':{'u':{'name':'BM'},'g':{'name':'Group'},'t':{'name':'Domain Admins'}},
              'edges':[{'source':'u','target':'g','relation':'MemberOf','record_id':0},
                       {'source':'g','target':'t','relation':'GenericAll','record_id':1}],
              'graph':nx.DiGraph([('u','g'),('g','t')])}
        before=analyze(data,['u'],'t')
        after=analyze(data,['u'],'t',1)
        self.assertTrue(before['u'])
        self.assertFalse(after['u'])
        delta=path_delta(data,['u'],'t',1)
        self.assertTrue(delta[0]['interrupted'])
        self.assertGreater(len(comparison_figure(data,['u'],'t',1).data),0)

    def test_no_change_when_non_path_record_removed(self):
        data={'objects':{'u':{'name':'BM'},'g':{'name':'Group'},'t':{'name':'Domain Admins'},
                         'x':{'name':'Other'},'y':{'name':'Other2'}},
              'edges':[{'source':'u','target':'g','relation':'MemberOf','record_id':0},
                       {'source':'g','target':'t','relation':'GenericAll','record_id':1},
                       {'source':'x','target':'y','relation':'GenericAll','record_id':2}],
              'graph':nx.DiGraph([('u','g'),('g','t'),('x','y')])}
        self.assertEqual(analyze(data,['u'],'t',None),analyze(data,['u'],'t',2))


if __name__=='__main__':
    unittest.main()
