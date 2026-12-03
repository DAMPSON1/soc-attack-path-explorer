"""Run with: py -3.13 -m unittest discover -s tests -v"""
import ast
import unittest
from pathlib import Path
from collections import Counter, defaultdict
import networkx as nx
from data_engine import (load_data, candidates, TRAVERSABLE, analyze,
                         graph_after_removal, structural_indicators, simulation_impact)
ROOT=Path(__file__).resolve().parents[1]

class GraphValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_data(ROOT/'ad_sampledata.zip')
        cls.users,cls.targets=candidates(cls.data)

    def test_data_loaded_and_indexed(self):
        d=self.data
        self.assertEqual(d['raw_count'],1718)
        self.assertEqual(len(d['edges']),11935)
        self.assertEqual(d['graph'].number_of_edges(),5581)
        self.assertEqual(len(set(e['record_id'] for e in d['edges'])),len(d['edges']))

    def test_graph_edges_match_whitelisted_records(self):
        from_records={(e['source'],e['target']) for e in self.data['edges'] if e['relation'] in TRAVERSABLE}
        self.assertEqual(from_records,set(self.data['graph'].edges()))

    def test_remove_only_one_record_parallel_edge_preserved(self):
        d=self.data; by_pair=defaultdict(list)
        for e in d['edges']:
            if e['relation'] in TRAVERSABLE:
                by_pair[e['source'],e['target']].append(e['record_id'])
        pair,ids=next((pair,ids) for pair,ids in by_pair.items() if len(ids)>1)
        reduced=graph_after_removal(d,ids[0])
        self.assertTrue(reduced.has_edge(*pair))
        self.assertTrue(d['graph'].has_edge(*pair))

    def test_remove_only_record_eliminates_pair(self):
        d=self.data; by_pair=defaultdict(list)
        for e in d['edges']:
            if e['relation'] in TRAVERSABLE:
                by_pair[e['source'],e['target']].append(e['record_id'])
        pair,ids=next((pair,ids) for pair,ids in by_pair.items() if len(ids)==1)
        self.assertFalse(graph_after_removal(d,ids[0]).has_edge(*pair))
        self.assertTrue(d['graph'].has_edge(*pair))

    def test_original_unchanged(self):
        d=self.data;before=d['graph'].number_of_edges()
        graph_after_removal(d,42)
        self.assertEqual(d['graph'].number_of_edges(),before)

    def test_reachability_not_increasing_after_removal(self):
        d=self.data
        users=[i for i,_ in self.users]
        targets=[i for i,_ in self.targets]
        baseline={v['id']:v['targets'] for v in structural_indicators(d,users,targets)}
        records=[e for e in d['edges'] if e['relation'] in TRAVERSABLE][:12]
        for e in records:
            changed={v['id']:v['targets'] for v in structural_indicators(d,users,targets,e['record_id'])}
            self.assertTrue(all(changed[i]<=v for i,v in baseline.items()))

    def test_simulation_summary_consistent(self):
        d=self.data
        users=[i for i,_ in self.users];targets=[i for i,_ in self.targets]
        rec=next(e['record_id'] for e in d['edges'] if e['relation'] in TRAVERSABLE)
        impact=simulation_impact(d,users,targets,rec)
        self.assertEqual(impact['before_pairs']-impact['after_pairs'],impact['lost_pairs'])
        self.assertGreaterEqual(impact['lost_pairs'],0)

    def test_path_valid_and_respects_direction(self):
        d=self.data;source=next(i for i,_ in self.users if nx.has_path(d['graph'],i,self.targets[0][0]));target=self.targets[0][0]
        paths=analyze(d,[source],target)[source]
        self.assertTrue(paths)
        for path in paths:
            self.assertEqual(path[0],source)
            self.assertEqual(path[-1],target)
            self.assertTrue(all(d['graph'].has_edge(a,b) for a,b in zip(path,path[1:])))

    def test_known_impactful_record(self):
        d=self.data
        users=[i for i,_ in self.users];targets=[i for i,_ in self.targets]
        change=simulation_impact(d,users,targets,2618)
        self.assertEqual(change['before_pairs'],129)
        self.assertEqual(change['after_pairs'],124)
        self.assertEqual(change['lost_pairs'],5)
        self.assertEqual(change['affected_accounts'],1)

    def test_all_python_sources_parse(self):
        for file in ('app.py','data_engine.py','visual_modes.py'):
            ast.parse((ROOT/file).read_text(encoding='utf-8'))

if __name__=='__main__':
    unittest.main()
