import os, unittest
from unittest.mock import patch
import law_client
import server

class Tests(unittest.TestCase):
    def test_index(self):
        self.assertEqual(len(server.GUIDELINE_INDEX),3871)
        self.assertEqual(len({i["source"] for i in server.GUIDELINE_INDEX}),9)
    def test_discover_catalog(self):
        self.assertIn("근로기준법",server.discover_childcare_laws("", "노무"))
    def test_no_key(self):
        with patch.dict(os.environ,{"LAW_GO_KR_OC":""}):
            self.assertIn("unavailable",server.discover_childcare_laws("영유아보육법"))
    def test_search(self):
        with patch("law_client.request",return_value={"LawSearch":{"totalCnt":"1","law":{"법령명한글":"영유아보육법","법령일련번호":"123","시행일자":"20260101"}}}):
            self.assertEqual(law_client.search("영유아보육법")["results"][0]["id"],"123")
    def test_articles(self):
        with patch("law_client.request",return_value={"법령":{"기본정보":{"법령명_한글":"테스트법"},"조문":{"조문단위":[{"조문번호":"24","조문가지번호":"2","조문내용":"본문","항":[{"항내용":"항"}]}]}}}):
            result=law_client.articles("123","24의2")
            self.assertIn("항",result["articles"][0]["text"])
    def test_invalid_id(self):
        with self.assertRaises(ValueError): law_client.articles("invalid")
    def test_readonly_tools(self):
        self.assertIn("검토",server.review_admin_document("안녕하세요","가정통신문"))
if __name__=="__main__": unittest.main()
