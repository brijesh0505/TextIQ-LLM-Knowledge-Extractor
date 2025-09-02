import re
from collections import Counter
from typing import List, Optional
import nltk

def _ensure(resource, path_hint, alt_names=()):
    try:
        nltk.data.find(path_hint)
    except LookupError:
        # try primary
        try:
            nltk.download(resource, quiet=True)
        except Exception:
            pass
    # some NLTK versions renamed resources; try alternates if provided
    for alt in alt_names:
        try:
            nltk.data.find(alt[1])
        except LookupError:
            try:
                nltk.download(alt[0], quiet=True)
            except Exception:
                pass

# Tokenizer (punkt vs punkt_tab)
_ensure("punkt", "tokenizers/punkt", alt_names=[("punkt_tab", "tokenizers/punkt_tab")])

# Tagger (averaged_perceptron_tagger vs averaged_perceptron_tagger_eng)
_ensure("averaged_perceptron_tagger", "taggers/averaged_perceptron_tagger",
        alt_names=[("averaged_perceptron_tagger_eng", "taggers/averaged_perceptron_tagger_eng")])

# Stopwords
_ensure("stopwords", "corpora/stopwords")

from nltk.corpus import stopwords
from nltk import word_tokenize, pos_tag

_STOP = set(stopwords.words("english"))

def guess_title(text: str) -> Optional[str]:
    if not text:
        return None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if len(s) <= 120 and not s.endswith("."):
            return s
        break
    return None

def top_noun_keywords(text: str, k: int = 3) -> List[str]:
    if not text:
        return []
    text = re.sub(r"\s+", " ", text)
    tokens = [w.lower() for w in word_tokenize(text)]
    tags = pos_tag(tokens)
    nouns = [w for w, t in tags if t.startswith("NN")]
    nouns = [w for w in nouns if w.isalpha() and w not in _STOP and len(w) >= 3]
    return [w for w, _ in Counter(nouns).most_common(k)]
