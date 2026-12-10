"""Cheap arm: TF-IDF + logistic regression trained on the same 2,400 provider answers."""
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

rows = [json.loads(l) for l in open("teacher.jsonl")]
train = [r for r in rows if r["split"] == "train"]
model = make_pipeline(make_union(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2),
                                 TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=2)),
                      LogisticRegression(C=10, max_iter=3000))
model.fit([r["text"] for r in train], [r["teacher"] for r in train])
with open("scored-tfidf.jsonl", "w") as f:
    for r in rows:
        if r["split"] == "train":
            continue
        p = model.predict_proba([r["text"]])[0]
        i = p.argmax()
        f.write(json.dumps({"id": r["id"], "split": r["split"], "label": r["teacher"],
                            "choice": model.classes_[i], "confidence": float(p[i])}) + "\n")
print("scored", sum(r["split"] != "train" for r in rows))
