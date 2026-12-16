
from copy import deepcopy
import json
import unittest
from test_contract import tool, report_request
class TocCoverageTests(unittest.TestCase):
 def test_nested_titles_require_exact_coverage(self):
  request=report_request()
  source=request['document']['source']
  source['toc_layout']['groups']=[{'id':str(i),'title':'分组'+str(i),'sections':['first','last'] if i==1 else []}for i in range(1,4)]
  payload=tool.report_payload('game-research',request)
  wire=json.loads(payload['contents'][0]['parts'][0]['text'])
  titles=[r['title'][0] for r in wire['contents']['toc_layout']['groups']]
  self.assertEqual(titles,['2','3','4'])
  _,_,items,_,_=tool.prepare_edit_request(request,'game-research')
  slots={str(i):r for i,r in enumerate(items,1)}
  valid={'items':[],'retained_ids':list(slots)}
  self.assertEqual(len(tool.response_items(json.dumps(valid),report_slots=slots)),len(slots))
  for missing in [titles, titles[:1]]:
   bad=deepcopy(valid);bad['retained_ids']=[k for k in bad['retained_ids'] if k not in missing]
   with self.assertRaises(tool.Failed):tool.response_items(json.dumps(bad),report_slots=slots)
  duplicate=deepcopy(valid);duplicate['retained_ids'].append(titles[0])
  with self.assertRaises(tool.Failed):tool.response_items(json.dumps(duplicate),report_slots=slots)
  instruction=payload['systemInstruction']['parts'][0]['text']
  for part in ['toc_layout','text_toc','groups[].title','retained_ids','宿主不会推断']:self.assertIn(part,instruction)
 def test_prior_prompts_and_payloads_are_still_explicitly_reconstructable(self):
  request=report_request()
  old=tool.report_payload('game-research',request,editor_version='1.2.0')
  new=tool.report_payload('game-research',request)
  self.assertEqual(tool.report.EDITOR_VERSION,'1.5.0')
  self.assertEqual(old['contents'],new['contents'])
  self.assertNotEqual(old['systemInstruction'],new['systemInstruction'])
  self.assertNotIn('嵌套在目录对象',old['systemInstruction']['parts'][0]['text'])
 def test_new_active_editor_is_separate_from_immutable_history(self):
  self.assertEqual(tool.report.EDITOR,tool.report.EDITORS['1.5.0'])
  self.assertEqual(tool.report.EDITORS['1.3.0'],tool.report.EDITOR_V1_2+tool.report.NESTED_SLOT_RULE_V1_3)
  prompt=tool.report.EDITOR
  for term in ['主动编辑','目标读者','封面','图中文字','控件','重复免责','指代','不设修改率','数字','证据强度','独立内容审核']:self.assertIn(term,prompt)
  self.assertNotIn('主动编辑',tool.report.EDITORS['1.3.0'])
 def test_new_prompt_exact_noops_match_live_candidate_and_saved_response_classifier(self):
  from test_contract import response_object
  import reassess_report
  request=report_request();_,_,items,_,_=tool.prepare_edit_request(request,'game-research')
  body={'items':[{'id':str(i),'text':item['text'],'reason':'原句已清楚，完整保留。'}for i,item in enumerate(items,1)],'retained_ids':[]}
  receipt=tool.candidate_receipt('game-research',request,lambda _:response_object(body),'fixture')
  self.assertEqual(receipt.get('report_response_policy'),'1.5.0');self.assertEqual(receipt['status'],'pass')
  replay=reassess_report.classify(tool,'game-research',request,receipt,{'visible_text':json.dumps(body,ensure_ascii=False)})
  self.assertEqual(replay['items'],receipt['items']);self.assertEqual(replay['document'],receipt['document'])
 def test_response_policy_matches_own_identity_in_adoption_and_reassessment(self):
  from test_contract import response_object,approve
  import reassess_report
  request=report_request();workflow='game-research'
  _,_,items,_,_=tool.prepare_edit_request(request,workflow)
  body={'items':[],'retained_ids':[str(i)for i in range(1,len(items)+1)]}
  for version in ['1.2.0','1.4.0']:
   receipt=tool.candidate_receipt(workflow,request,lambda _:response_object(body),'fixture',editor_version=version)
   reviews=[approve(row)for row in receipt['items']]+[approve({'id':'/report-review','review_key':receipt['report_review_key']})]
   for wrong in [v for v in ['1.2.0','1.4.0','9.9.9',None]if v!=version]:
    bad=deepcopy(receipt);bad['report_response_policy']=wrong
    with self.subTest(version=version,wrong=wrong):
     with self.assertRaisesRegex(tool.Failed,'report_response_policy_identity_mismatch'):tool.adoption_check(workflow,request,bad,reviews)
     with self.assertRaisesRegex(tool.Failed,'report_response_policy_identity_mismatch'):reassess_report.classify(tool,workflow,request,bad,{'visible_text':json.dumps(body)})
   for remove in [False,True]:
    old=deepcopy(receipt)
    if remove:old.pop('report_response_policy',None)
    self.assertEqual(tool.adoption_check(workflow,request,old,reviews)['status'],'pass')
    rebuilt=reassess_report.classify(tool,workflow,request,old,{'visible_text':json.dumps(body)})
    self.assertEqual(rebuilt['document'],old['document'])
if __name__=='__main__':unittest.main()
