
from src.vc_sentiment import tag_theme_sentiment


def test_positive_theme_sentiment():
    text = "We back AI infrastructure and invest in machine learning companies."
    sentiment = tag_theme_sentiment(text)
    assert sentiment["ai_ml"]["final_score"] >= 3


def test_negative_theme_sentiment_penalty():
    text = "We avoid crypto and do not invest in web3 token projects."
    sentiment = tag_theme_sentiment(text)
    assert sentiment["web3_crypto"]["negative"] > 0
