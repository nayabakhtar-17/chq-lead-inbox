import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from scoring import score_lead


def lead(post_text, contact="", city=""):
    return {"post_text": post_text, "contact": contact, "city": city}


def test_hamza_is_100_hot():
    l = lead("Looking for someone to make a website for my dental clinic. Budget around PKR 40,000.",
             contact="0300-1112233", city="Rawalpindi")
    assert score_lead(l) == (100, "hot")


def test_hira_is_70_warm():
    l = lead("Looking for a marketing agency to run our Instagram ads.", city="Lahore")
    assert score_lead(l) == (70, "warm")


def test_fatima_is_0_cold():
    l = lead("Thinking about starting a YouTube channel for my tuition academy someday.")
    assert score_lead(l) == (0, "cold")


def test_happy_is_not_app():
    assert score_lead(lead("I am so happy today"))[0] == 0


def test_dollar_sign_counts():
    assert score_lead(lead("Pay $500"))[0] == 15
