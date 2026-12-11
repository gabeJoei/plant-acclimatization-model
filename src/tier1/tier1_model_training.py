import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report, confusion_matrix, f1_score
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, plot_tree



# note: running this would take like 10-15 seconds depending on your pc...
# ---------- 1. Load ----------
df = pd.read_csv("data/preprocessed/processed_plant_data.csv")


# ORDER MATTERS: the ESP32 must use the same order
features = [                       
    "temperature",
    "humidity",
    "light_intensity",
    "vpd",
    "temperature_rate_of_change_deltas",
    "humidity_rate_of_change_deltas",
    "light_intensity_rate_of_change_deltas",
    "vpd_rate_of_change_deltas",
]
X, y = df[features], df["stress_label"] # the one we want to predict

# ---------- 2. Split ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ---------- 3. Tune ----------
param_grid = {
    "max_depth": [3, 4, 5, 6, 8, 10],
    "min_samples_leaf": [3, 5, 10, 20],
    "min_samples_split": [2, 10, 20],
    "ccp_alpha": [0, 0.001, 0.005, 0.01],
    "class_weight": [None, "balanced"],
}
grid = GridSearchCV( # Maximizes the F1 score by finding the best hyperparameter combination
    DecisionTreeClassifier(criterion="gini", random_state=42),
    param_grid,
    scoring="f1_macro",
    cv=min(5, y_train.value_counts().min()),
    n_jobs=-1,
)
grid.fit(X_train, y_train)
best = grid.best_estimator_

# ---------- 4. Evaluate ----------
pred = best.predict(X_test)
print("Best params:", grid.best_params_)
print(f"CV F1 {grid.best_score_:.3f} | "
      f"Train F1 {f1_score(y_train, best.predict(X_train), average='macro'):.3f} | "
      f"Test F1 {f1_score(y_test, pred, average='macro'):.3f}")
print(classification_report(y_test, pred))
print(confusion_matrix(y_test, pred))
print("Leaves:", best.get_n_leaves(), "Depth:", best.get_depth())

joblib.dump(best, "src/tier1/models/plant_health_model.pkl")
joblib.dump(features, "src/tier1/models/plant_features.pkl")

# ---------- 5. Export to C++ ----------
tree, classes = best.tree_, list(best.classes_)

def gen(node=0, indent=1):
    pad = "  " * indent
    if tree.feature[node] == -2:                       # leaf
        i = tree.value[node][0].argmax()
        return f"{pad}return {i};  // {classes[i]}\n"
    f, t = tree.feature[node], tree.threshold[node]
    return (f"{pad}if (x[{f}] <= {t:.6f}f) {{  // {features[f]}\n"
            + gen(tree.children_left[node], indent + 1)
            + f"{pad}}} else {{\n"
            + gen(tree.children_right[node], indent + 1)
            + f"{pad}}}\n")

with open("src/tier1/models/decision_tree_model.h", "w") as fh:
    fh.write("#pragma once\n")
    fh.write("// x = {" + ", ".join(features) + "}\n")
    fh.write("static const char *CLASS_NAMES[] = {"
             + ", ".join(f'"{c}"' for c in classes) + "};\n")
    fh.write("inline int predictStress(const float *x) {\n" + gen() + "}\n")
print("Wrote model.h | classes:", classes)

n_leaves = best.get_n_leaves()
depth = best.get_depth()

plt.figure(figsize=(max(20, n_leaves * 1.5), max(8, depth * 3)))
plot_tree(
    best,
    feature_names=features,
    class_names=[str(c) for c in best.classes_],
    filled=True,
    rounded=True,
    impurity=False,
    label="root",
    fontsize=10,
    precision=2,
)
plt.title("Plant Health Decision Tree")
plt.savefig("decision_tree.png", dpi=150, bbox_inches="tight")
plt.savefig("decision_tree.svg", bbox_inches="tight")
plt.show() 
plt.close()

n_leaves = best.get_n_leaves()
n_internal = n_leaves - 1
print("Internal nodes:", n_internal, "| Leaves:", n_leaves, "| Depth:", best.get_depth())
print("Rough Flash for model code:", n_internal * 16, "to", n_internal * 24, "bytes")

