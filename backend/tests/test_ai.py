import unittest
import os,sys
from unittest.mock import patch
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from app.services.ai import extract_resume_text, chunk_resume, score_resume, answer_question
from app.services.ai.matcher import find_skills
from app.services.ai.parser import ResumeParseError
class Tests(unittest.TestCase):
 def test_extract(self):
  self.assertEqual(extract_resume_text(b'Python','cv.txt'),'Python')
 def test_invalid(self):
  with self.assertRaises(ResumeParseError): extract_resume_text(b'abc','x.exe')
 def test_chunks(self):
  self.assertGreater(len(chunk_resume('Python '*200,chunk_size=120,overlap=20)),3)
 def test_boundary(self):
  m,missing=find_skills('NoSQL JavaScript',['SQL','JavaScript'])
  self.assertEqual(m,['JavaScript'])
  self.assertEqual(missing,['SQL'])
 def test_score(self):
  r=score_resume('Python FastAPI SQL','Python FastAPI',['Python','FastAPI','SQL'],jd_embedding=[1.,0.],cv_embedding=[1.,0.])
  self.assertAlmostEqual(r['match_score'],88.33,places=2)
  self.assertEqual(r['missing_skills'],['SQL'])
 @patch.dict(os.environ,{'OPENAI_API_KEY':''})
 def test_rag(self):
  r=answer_question('Who uses FastAPI?',[{'resume_id':1,'text':'FastAPI experience'}])
  self.assertEqual(r['sources'][0]['resume_id'],1)
if __name__=='__main__':unittest.main()
