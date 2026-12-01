import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(42)
X = np.column_stack([ rng.integers(1, 6, 500),
    rng.integers(1, 6, 500),
    rng.integers(1, 6, 500),
    rng.integers(0, 61, 500),
      ])

score = ( 3 * X[:, 0] +
          2 * X[:, 1] +
          2 * X[:, 2] -
          0.15 * X[:, 3]
            )

y = np.where(
    score >= 22, "High",
    np.where(score >= 15, "Medium", "Low") 
    )

X_train, X_test, y_train, y_test = train_test_split(
     X,
     y,
     test_size=0.2,
     random_state=42,
     stratify=y 
     )

pipeline = Pipeline([
    ('scale', StandardScaler()),
    ('model', LogisticRegression(max_iter=1000)),
      ])

pipeline.fit(X_train, y_train)

print( 'Restaurant model accuracy:',
       round(pipeline.score(X_test, y_test), 3) )

joblib.dump(pipeline, 'restaurant_pipeline.joblib')
print('Saved restaurant_pipeline.joblib')