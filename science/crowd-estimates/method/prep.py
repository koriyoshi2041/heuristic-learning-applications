from data import *
import numpy as np

D = [22, 37, 51, 81, 97]
if __name__ == "__main__":
    d = read("domains").query("domain_id in @D")
    print(d[["domain_name", "domain_description"]].to_string(index=False))
    t = read("tasks").query("domain_id in @D").sort_values(["domain_id", "task_id"])
    t["split"] = np.where(t.groupby("domain_id").cumcount() % 2 == 0, "dev", "test")
    print(
        t.query('split=="dev"')[
            ["task_id", "domain_id", "prompt", "correct_answer"]
        ].to_string(index=False, max_colwidth=52)
    )
    a = read("answers")
    z = a[a["cues"].isna()].merge(t, on="task_id")
    print(z.shape, z.confidence.value_counts().head(10))
    z["answer"] = pd.to_numeric(z.answer, errors="coerce")
    print(
        z.groupby("domain_id").agg(
            {
                "answer": ["count", "min", "max"],
                "confidence": "count",
                "user_id": "nunique",
            }
        )
    )
    print(z.groupby("task_id").size().describe())
    z[
        [
            "task_id",
            "domain_id",
            "user_id",
            "confidence",
            "answer",
            "correct_answer",
            "split",
        ]
    ].to_csv(root / "crowd.csv", index=False)
    t[
        ["task_id", "domain_id", "prompt", "correct_answer", "split", "path_to_media"]
    ].to_csv(root / "questions.csv", index=False)
