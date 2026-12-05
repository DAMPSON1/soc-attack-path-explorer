"""Regression tests for presentation bugs found during Windows review."""
import ast
from pathlib import Path
import unittest
from data_engine import load_data, candidates, analyze, graph_after_removal
from investigation_options import simulation_record_options

ROOT=Path(__file__).resolve().parents[1]
class ReviewFixes(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=load_data(ROOT/'ad_sampledata.zip')
  cls.users,cls.targets=candidates(cls.data)

 def test_simulation_options_match_analyzed_paths_independent_of_layout(self):
  target=self.targets[0][0]
  selected=[u for u,o in self.users if __import__('networkx').has_path(self.data['graph'],u,target)][:5]
  baseline=analyze(self.data,selected,target)
  choices=simulation_record_options(self.data,baseline,lambda u:self.data['objects'][u]['name'].split('@')[0])
  self.assertTrue(choices,'Selected user paths must offer removable records even if hierarchy layout is active')
  valid_pairs={(a,b) for paths in baseline.values() for p in paths for a,b in zip(p,p[1:])}
  self.assertTrue(all((self.data['edges'][e['value']]['source'], self.data['edges'][e['value']]['target']) in valid_pairs for e in choices))

 def test_hover_details_include_all_bundle_record_ids(self):
  from app import layout_elements
  target=self.targets[0][0]
  source=next(u for u,_ in self.users if __import__('networkx').has_path(self.data['graph'],u,target))
  paths=analyze(self.data,[source],target)
  elements,_=layout_elements(paths,[source],target,'preset')
  links=[e['data'] for e in elements if 'source' in e['data']]
  self.assertTrue(links)
  for edge in links:
   self.assertEqual(len(edge['record_details']),edge['record_count'])
   self.assertEqual([r['record_id'] for r in edge['record_details']],edge['record_ids'])
  source_code=(ROOT/'app.py').read_text()
  self.assertIn("d.get('record_details')",source_code)

 def test_network_node_labels_are_readable_without_hidden_short_names(self):
  from app import layout_elements
  target=self.targets[0][0]
  source=next(u for u,_ in self.users if __import__('networkx').has_path(self.data['graph'],u,target))
  elements,_=layout_elements(analyze(self.data,[source],target),[source],target,'preset')
  for e in elements:
   d=e['data']
   if 'source' in d:continue
   short_name=d['full'].split('@')[0]
   if len(short_name)<=38:
    self.assertTrue(d['label'].startswith(short_name))
  source_text=(ROOT/'app.py').read_text()
  self.assertIn("'text-wrap':'wrap'",source_text)
  self.assertIn("id='edge-hover-card'",source_text)
  self.assertIn("def edge_hover_card(",source_text)

 def test_duplicate_records_not_conflated(self):
  grouped={}
  for e in self.data['edges']:
   grouped.setdefault((e['source'],e['target']),[]).append(e)
  duplicated=next((es for es in grouped.values() if len([e for e in es if e['relation'] in __import__('data_engine').TRAVERSABLE])>=2),None)
  self.assertIsNotNone(duplicated)
  removable=next(e['record_id'] for e in duplicated if e['relation'] in __import__('data_engine').TRAVERSABLE)
  edge=self.data['edges'][removable]
  self.assertTrue(graph_after_removal(self.data,removable).has_edge(edge['source'],edge['target']))

 def test_ui_callback_uses_layout_independent_baseline_for_simulation_choices(self):
  source=(ROOT/'app.py').read_text()
  tree=ast.parse(source)
  fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='record_choices')
  code=ast.get_source_segment(source,fn)
  self.assertIn('baseline=analyze(data,(sources or [])[:5],target,None)',code)
  self.assertIn('simulation_record_options(data,baseline',code)
  self.assertNotIn('if (e[\'source\'],e[\'target\']) in visible_pairs',code)

 def test_all_records_search_supports_specific_record_id(self):
  from app import record_choices
  from data_engine import TRAVERSABLE
  record=next(e for e in self.data['edges'] if e['relation'] in TRAVERSABLE)
  result=record_choices('all',str(record['record_id']),[],None,'ALL',None)
  self.assertTrue(any(x['value']==record['record_id'] for x in result))
  self.assertGreater(len(record_choices('all','',[],None,'ALL',None)),0)

 def test_matrix_and_account_clicks_do_not_force_tab_change(self):
  source=(ROOT/'app.py').read_text();tree=ast.parse(source)
  fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='linked_select')
  code=ast.get_source_segment(source,fn)
  self.assertIn("ctx.triggered_id=='reach-matrix'",code)
  self.assertIn("return [uid],tid,'network-view'",code)
  self.assertEqual(code.count("'network-view'"),1)

 def test_node_highlight_can_reset_via_store(self):
  source=(ROOT/'app.py').read_text()
  self.assertIn("Output('node-focus-store','data')",source)
  self.assertIn("'network.elements' in ctx.triggered_prop_ids",source)
  self.assertIn("if not focus and not permission:return styles",source)

if __name__=='__main__':unittest.main()
