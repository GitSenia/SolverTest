import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

from src.services.servises import type_of_batton
from src.tests.pars import _apply_answer, _response_form


PAGE = """
<form id="responseform" action="https://lms.bsuir.by/mod/quiz/processattempt.php?cmid=1">
  <div class="que multichoice">
    <span class="qno">1</span>
    <input type="hidden" name="q1:1_:sequencecheck" value="1">
    <div class="answer">
      <div class="r0"><input type="radio" name="q1:1_answer" value="0"></div>
      <div class="r1"><input type="radio" name="q1:1_answer" value="1"></div>
    </div>
  </div>
  <div class="que multichoice">
    <span class="qno">2</span>
    <input type="hidden" name="q1:2_:sequencecheck" value="3">
    <div class="answer">
      <div class="r0"><input type="radio" name="q1:2_answer" value="0"></div>
      <div class="r1"><input type="radio" name="q1:2_answer" value="1"></div>
    </div>
  </div>
  <input type="hidden" name="nextpage" value="1">
</form>
"""

CHECKBOX = """
<div class="que multichoice">
  <div class="qtext"><p>Какие утверждения верны?</p></div>
  <div class="answer">
    <div class="r0">
      <input type="checkbox" name="q1:1_choice0" value="1">
      <div class="flex-fill"><p>да</p></div>
    </div>
    <div class="r1">
      <input type="checkbox" name="q1:1_choice1" value="1">
      <div class="flex-fill"><p>нет</p></div>
    </div>
  </div>
</div>
"""

TEXT = """
<div class="que shortanswer">
  <div class="qtext"><p>Столица</p></div>
  <input type="text" name="q1:3_answer" value="">
</div>
"""


class PageParseTest(unittest.TestCase):
    def test_finds_every_question_on_the_page(self):
        soup = BeautifulSoup(PAGE, "html.parser")
        form = _response_form(soup)
        questions = form.find_all("div", class_="que")
        self.assertEqual(len(questions), 2)
        self.assertEqual(form.get("action").endswith("processattempt.php?cmid=1"), True)
        self.assertEqual(form.find("input", {"name": "nextpage"}).get("value"), "1")

    def test_answer_fills_only_its_own_question(self):
        soup = BeautifulSoup(PAGE, "html.parser")
        first, second = _response_form(soup).find_all("div", class_="que")
        post_data = {}
        _apply_answer(first, 1, post_data)
        self.assertEqual(post_data["q1:1_answer"], "1")
        self.assertEqual(post_data["q1:1_:sequencecheck"], "1")
        self.assertNotIn("q1:2_answer", post_data)

        _apply_answer(second, 0, post_data)
        self.assertEqual(post_data["q1:2_answer"], "0")
        self.assertEqual(post_data["q1:2_:sequencecheck"], "3")

    def test_checkbox_marks_selected_choices_only(self):
        soup = BeautifulSoup(CHECKBOX, "html.parser")
        post_data = {}
        _apply_answer(soup, [0], post_data)
        self.assertEqual(post_data["q1:1_choice0"], 1)
        self.assertEqual(post_data["q1:1_choice1"], 0)


class QuestionTypeTest(unittest.TestCase):
    @patch("src.services.servises.solv_checkbox", return_value=[0])
    @patch("src.services.servises.solv_radio", return_value=1)
    @patch("src.services.servises.solv_text", return_value="минск")
    def test_checkbox_radio_and_text_go_to_their_solvers(self, text, radio, checkbox):
        self.assertEqual(type_of_batton(BeautifulSoup(CHECKBOX, "html.parser")), [0])
        checkbox.assert_called_once()
        radio.assert_not_called()

        radio.reset_mock()
        self.assertEqual(type_of_batton(BeautifulSoup(PAGE, "html.parser").find("div", class_="que")), 1)
        radio.assert_called_once()

        self.assertEqual(type_of_batton(BeautifulSoup(TEXT, "html.parser")), "минск")
        text.assert_called_once()


if __name__ == "__main__":
    unittest.main()
