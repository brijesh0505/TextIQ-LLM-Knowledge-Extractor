from app.services.nlp import guess_title, top_noun_keywords

def test_guess_title():
    text = "My Article\nThis is a paragraph."
    assert guess_title(text) == "My Article"

def test_keywords_basic():
    text = "Data science uses data and models. Models learn patterns from data."
    kws = top_noun_keywords(text, k=3)
    assert isinstance(kws, list)
    assert len(kws) <= 3
    