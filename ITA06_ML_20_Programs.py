"""
ITA06 - MACHINE LEARNING LAB
All 20 experiment programs in one Python file.

Requirements:
    pip install numpy pandas scikit-learn

How to use:
    1. Save this file as ITA06_ML_20_Programs.py
    2. Run it using Python.
    3. Each experiment is a separate function.
    4. To run one experiment, uncomment its function call at the bottom.
    5. The datasets marked "sample/illustrative" are for lab practice only.

Note:
    Experiment 17 is implemented as ACTUAL MOBILE PRICE REGRESSION
    (predicting a numerical price), because the lab title says Mobile
    Price Prediction. If your faculty provides a price_range dataset,
    use a classifier instead.
"""

import numpy as np
import pandas as pd

from sklearn.datasets import load_iris, make_blobs
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.metrics import (
    accuracy_score, mean_squared_error, r2_score,
    classification_report, confusion_matrix
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import (
    LinearRegression, LogisticRegression, Perceptron
)
from sklearn.neural_network import MLPClassifier
from sklearn.mixture import GaussianMixture
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


# ------------------------------------------------------------
# EXPERIMENT 1: FIND-S ALGORITHM
# ------------------------------------------------------------
def experiment_01_find_s():
    print("\nEXPERIMENT 1: FIND-S")

    # Attributes: Sky, AirTemp, Humidity, Wind, Water, Forecast
    data = [
        ["Sunny", "Warm", "Normal", "Strong", "Warm", "Same"],
        ["Sunny", "Warm", "High", "Strong", "Warm", "Same"],
        ["Rainy", "Cold", "High", "Strong", "Warm", "Change"],
        ["Sunny", "Warm", "High", "Strong", "Cool", "Change"]
    ]
    target = ["Yes", "Yes", "No", "Yes"]

    hypothesis = ["0"] * len(data[0])

    for row, label in zip(data, target):
        if label == "Yes":
            for j in range(len(hypothesis)):
                if hypothesis[j] == "0":
                    hypothesis[j] = row[j]
                elif hypothesis[j] != row[j]:
                    hypothesis[j] = "?"

    print("Final hypothesis:", hypothesis)


# ------------------------------------------------------------
# EXPERIMENT 2: CANDIDATE ELIMINATION ALGORITHM
# ------------------------------------------------------------
def experiment_02_candidate_elimination():
    print("\nEXPERIMENT 2: CANDIDATE ELIMINATION")

    data = [
        ["Sunny", "Warm", "Normal", "Strong", "Warm", "Same"],
        ["Sunny", "Warm", "High", "Strong", "Warm", "Same"],
        ["Rainy", "Cold", "High", "Strong", "Warm", "Change"],
        ["Sunny", "Warm", "High", "Strong", "Cool", "Change"]
    ]
    target = ["Yes", "Yes", "No", "Yes"]
    n = len(data[0])

    S = [["0"] * n]
    G = [["?"] * n]

    def covers(h, x):
        return all(h[i] == "?" or h[i] == x[i] for i in range(n))

    def more_general_or_equal(h1, h2):
        return all(a == "?" or a == b for a, b in zip(h1, h2))

    for x, label in zip(data, target):
        if label == "Yes":
            G = [g for g in G if covers(g, x)]
            new_S = []
            for s in S:
                if covers(s, x):
                    new_S.append(s)
                else:
                    gen = [
                        x[i] if s[i] == "0" else
                        ("?" if s[i] != x[i] else s[i])
                        for i in range(n)
                    ]
                    if all(general for general in [True]):
                        new_S.append(gen)
            S = new_S
            S = [s for s in S if any(more_general_or_equal(g, s) for g in G)]
        else:
            new_G = []
            for g in G:
                if covers(g, x):
                    for i in range(n):
                        if g[i] == "?":
                            for value in sorted({row[i] for row, lab in zip(data, target)
                                                 if lab == "Yes"}):
                                if value != x[i]:
                                    spec = g.copy()
                                    spec[i] = value
                                    if any(covers(spec, row) for row, lab in zip(data, target)
                                           if lab == "Yes"):
                                        new_G.append(spec)
                else:
                    new_G.append(g)
            G = [
                g for g in new_G
                if not any(
                    other != g and more_general_or_equal(g, other)
                    for other in new_G
                )
            ]

    print("Specific boundary S:", S)
    print("General boundary G:", G)
    print("Note: Candidate Elimination is sensitive to the training examples.")


# ------------------------------------------------------------
# EXPERIMENT 3: ID3 DECISION TREE
# ------------------------------------------------------------
def experiment_03_id3_decision_tree():
    print("\nEXPERIMENT 3: ID3-STYLE DECISION TREE")

    # Small categorical Play Tennis dataset
    df = pd.DataFrame({
        "Outlook": ["Sunny", "Sunny", "Overcast", "Rain", "Rain",
                    "Rain", "Overcast", "Sunny", "Sunny", "Rain",
                    "Sunny", "Overcast", "Overcast", "Rain"],
        "Temperature": ["Hot", "Hot", "Hot", "Mild", "Cool", "Cool",
                        "Cool", "Mild", "Cool", "Mild", "Mild", "Mild",
                        "Hot", "Mild"],
        "Humidity": ["High", "High", "High", "High", "Normal", "Normal",
                     "Normal", "High", "Normal", "Normal", "Normal",
                     "High", "Normal", "High"],
        "Wind": ["Weak", "Strong", "Weak", "Weak", "Weak", "Strong",
                 "Strong", "Weak", "Weak", "Weak", "Strong", "Strong",
                 "Weak", "Strong"],
        "Play": ["No", "No", "Yes", "Yes", "Yes", "No", "Yes",
                 "No", "Yes", "Yes", "Yes", "Yes", "Yes", "No"]
    })

    X = pd.get_dummies(df.drop("Play", axis=1))
    y = df["Play"]

    model = DecisionTreeClassifier(criterion="entropy", random_state=42)
    model.fit(X, y)

    print("Training accuracy:", model.score(X, y))
    sample = pd.DataFrame([{
        "Outlook": "Sunny", "Temperature": "Cool",
        "Humidity": "High", "Wind": "Strong"
    }])
    sample = pd.get_dummies(sample).reindex(columns=X.columns, fill_value=0)
    print("Prediction:", model.predict(sample)[0])


# ------------------------------------------------------------
# EXPERIMENT 4: ANN USING BACKPROPAGATION
# ------------------------------------------------------------
def experiment_04_ann_backpropagation():
    print("\nEXPERIMENT 4: ANN BACKPROPAGATION")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(10,), activation="relu",
                      solver="adam", max_iter=2000, random_state=42)
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))


# ------------------------------------------------------------
# EXPERIMENT 5: K-NEAREST NEIGHBOURS
# ------------------------------------------------------------
def experiment_05_knn():
    print("\nEXPERIMENT 5: KNN")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = make_pipeline(
        StandardScaler(),
        KNeighborsClassifier(n_neighbors=5, metric="euclidean")
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("Predicted classes:", pred)


# ------------------------------------------------------------
# EXPERIMENT 6: NAIVE BAYES CLASSIFICATION
# ------------------------------------------------------------
def experiment_06_naive_bayes():
    print("\nEXPERIMENT 6: NAIVE BAYES")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = GaussianNB()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("Confusion matrix:\n", confusion_matrix(y_test, pred))


# ------------------------------------------------------------
# EXPERIMENT 7: LOGISTIC REGRESSION
# ------------------------------------------------------------
def experiment_07_logistic_regression():
    print("\nEXPERIMENT 7: LOGISTIC REGRESSION")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000, random_state=42)
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))


# ------------------------------------------------------------
# EXPERIMENT 8: LINEAR REGRESSION
# ------------------------------------------------------------
def experiment_08_linear_regression():
    print("\nEXPERIMENT 8: LINEAR REGRESSION")

    X = np.array([1, 2, 3, 4, 5]).reshape(-1, 1)
    y = np.array([35, 40, 50, 55, 65])

    model = LinearRegression()
    model.fit(X, y)

    pred = model.predict(X)
    print("Slope:", model.coef_[0])
    print("Intercept:", model.intercept_)
    print("Predicted values:", pred)
    print("MSE:", mean_squared_error(y, pred))
    print("R2 score:", r2_score(y, pred))


# ------------------------------------------------------------
# EXPERIMENT 9: LINEAR VS POLYNOMIAL REGRESSION
# ------------------------------------------------------------
def experiment_09_linear_vs_polynomial():
    print("\nEXPERIMENT 9: LINEAR VS POLYNOMIAL REGRESSION")

    X = np.array([1, 2, 3, 4, 5, 6]).reshape(-1, 1)
    y = np.array([15, 25, 45, 70, 100, 135])

    linear_model = LinearRegression()
    linear_model.fit(X, y)
    linear_pred = linear_model.predict(X)

    polynomial_model = make_pipeline(
        PolynomialFeatures(degree=2, include_bias=False),
        LinearRegression()
    )
    polynomial_model.fit(X, y)
    poly_pred = polynomial_model.predict(X)

    print("Linear MSE:", mean_squared_error(y, linear_pred))
    print("Linear R2:", r2_score(y, linear_pred))
    print("Polynomial MSE:", mean_squared_error(y, poly_pred))
    print("Polynomial R2:", r2_score(y, poly_pred))


# ------------------------------------------------------------
# EXPERIMENT 10: EXPECTATION MAXIMIZATION
# ------------------------------------------------------------
def experiment_10_expectation_maximization():
    print("\nEXPERIMENT 10: EXPECTATION MAXIMIZATION (GMM)")

    X, _ = make_blobs(
        n_samples=200, centers=3, cluster_std=1.0, random_state=42
    )

    model = GaussianMixture(
        n_components=3, covariance_type="full",
        max_iter=100, random_state=42
    )
    model.fit(X)
    labels = model.predict(X)

    print("Cluster labels:", np.unique(labels))
    print("First 10 assignments:", labels[:10])


# ------------------------------------------------------------
# EXPERIMENT 11: CREDIT SCORE CLASSIFICATION
# ------------------------------------------------------------
def experiment_11_credit_score_classification():
    print("\nEXPERIMENT 11: CREDIT SCORE CLASSIFICATION")

    # Illustrative data only
    data = pd.DataFrame({
        "Income": [25000, 30000, 45000, 50000, 60000, 70000,
                   22000, 40000, 80000, 55000, 35000, 90000],
        "Debt": [20000, 25000, 15000, 18000, 10000, 12000,
                 22000, 16000, 8000, 14000, 19000, 5000],
        "Payment_History": [0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1],
        "Credit_Score": ["Low", "Low", "Medium", "Medium", "High",
                         "High", "Low", "Medium", "High", "High",
                         "Low", "High"]
    })

    X = data.drop("Credit_Score", axis=1)
    y = data["Credit_Score"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = DecisionTreeClassifier(
        criterion="gini", max_depth=4, random_state=42
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("Prediction for first test row:", pred[0])


# ------------------------------------------------------------
# EXPERIMENT 12: IRIS CLASSIFICATION USING KNN
# ------------------------------------------------------------
def experiment_12_iris_knn():
    print("\nEXPERIMENT 12: IRIS KNN")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = make_pipeline(
        StandardScaler(),
        KNeighborsClassifier(n_neighbors=5)
    )
    model.fit(X_train, y_train)

    new_flower = [[5.1, 3.5, 1.4, 0.2]]
    result = model.predict(new_flower)[0]

    print("Accuracy:", model.score(X_test, y_test))
    print("Predicted flower:", iris.target_names[result])


# ------------------------------------------------------------
# EXPERIMENT 13: CAR PRICE PREDICTION
# ------------------------------------------------------------
def experiment_13_car_price_prediction():
    print("\nEXPERIMENT 13: CAR PRICE PREDICTION")

    # Illustrative data; price is in lakh rupees
    data = pd.DataFrame({
        "Year": [2015, 2017, 2018, 2019, 2020, 2021,
                 2016, 2018, 2022, 2019, 2017, 2023],
        "Kilometers": [70000, 50000, 40000, 30000, 25000, 15000,
                       80000, 45000, 10000, 35000, 60000, 5000],
        "Owners": [2, 1, 1, 1, 1, 1, 3, 2, 1, 1, 2, 1],
        "Price": [4.5, 6.0, 7.0, 8.0, 9.0, 10.5,
                  3.8, 6.5, 12.0, 7.5, 5.0, 14.0]
    })

    X = data[["Year", "Kilometers", "Owners"]]
    y = data["Price"]

    model = LinearRegression()
    model.fit(X, y)

    new_car = pd.DataFrame([{
        "Year": 2021, "Kilometers": 20000, "Owners": 1
    }])

    print("Predicted car price (lakhs):", model.predict(new_car)[0])


# ------------------------------------------------------------
# EXPERIMENT 14: HOUSE PRICE PREDICTION
# ------------------------------------------------------------
def experiment_14_house_price_prediction():
    print("\nEXPERIMENT 14: HOUSE PRICE PREDICTION")

    # Illustrative data; price is in lakh rupees
    data = pd.DataFrame({
        "Area": [1000, 1200, 1500, 1800, 2000, 2200,
                 900, 1400, 1700, 2500, 1100, 2100],
        "Bedrooms": [2, 2, 3, 3, 3, 4, 2, 3, 3, 4, 2, 4],
        "Bathrooms": [1, 2, 2, 2, 3, 3, 1, 2, 2, 3, 1, 3],
        "Age": [10, 8, 5, 4, 3, 2, 15, 6, 5, 1, 12, 3],
        "Price": [35, 42, 55, 65, 75, 85, 30, 50, 60, 100, 38, 82]
    })

    X = data[["Area", "Bedrooms", "Bathrooms", "Age"]]
    y = data["Price"]

    model = LinearRegression()
    model.fit(X, y)

    new_house = pd.DataFrame([{
        "Area": 1600, "Bedrooms": 3, "Bathrooms": 2, "Age": 4
    }])

    print("Predicted house price (lakhs):", model.predict(new_house)[0])


# ------------------------------------------------------------
# EXPERIMENT 15: IRIS CLASSIFICATION USING NAIVE BAYES
# ------------------------------------------------------------
def experiment_15_iris_naive_bayes():
    print("\nEXPERIMENT 15: IRIS NAIVE BAYES")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = GaussianNB()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("Predicted classes:", pred)


# ------------------------------------------------------------
# EXPERIMENT 16: COMPARISON OF CLASSIFICATION ALGORITHMS
# ------------------------------------------------------------
def experiment_16_compare_classifiers():
    print("\nEXPERIMENT 16: CLASSIFIER COMPARISON")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    models = {
        "Logistic Regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000)
        ),
        "KNN": make_pipeline(
            StandardScaler(), KNeighborsClassifier(n_neighbors=5)
        ),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "SVM": make_pipeline(StandardScaler(), SVC(kernel="linear")),
        "Naive Bayes": GaussianNB()
    }

    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        print(name, "Accuracy:", round(accuracy_score(y_test, pred), 4))


# ------------------------------------------------------------
# EXPERIMENT 17: MOBILE PRICE PREDICTION (REGRESSION)
# ------------------------------------------------------------
def experiment_17_mobile_price_prediction():
    print("\nEXPERIMENT 17: MOBILE PRICE PREDICTION (REGRESSION)")

    # Illustrative sample dataset; target is actual price in rupees.
    data = pd.DataFrame({
        "RAM_GB": [2, 3, 4, 4, 6, 6, 8, 8, 12, 12, 16, 8],
        "Storage_GB": [32, 32, 64, 128, 64, 128, 128, 256, 256, 512, 512, 128],
        "Battery_mAh": [3000, 3500, 4000, 4500, 4000, 4500,
                        4500, 5000, 5000, 5000, 5500, 4500],
        "Camera_MP": [8, 12, 13, 16, 24, 48, 48, 50, 50, 64, 108, 64],
        "Price": [6000, 8000, 10000, 12000, 15000, 18000,
                  22000, 28000, 35000, 45000, 65000, 25000]
    })

    X = data.drop("Price", axis=1)
    y = data["Price"]

    model = RandomForestRegressor(
        n_estimators=100, random_state=42
    )
    model.fit(X, y)

    new_mobile = pd.DataFrame([{
        "RAM_GB": 8, "Storage_GB": 256,
        "Battery_mAh": 5000, "Camera_MP": 50
    }])

    print("Predicted mobile price (Rs.):", model.predict(new_mobile)[0])
    print("Note: This is a small illustrative dataset, not market-grade data.")


# ------------------------------------------------------------
# EXPERIMENT 18: PERCEPTRON IRIS CLASSIFICATION
# ------------------------------------------------------------
def experiment_18_perceptron_iris():
    print("\nEXPERIMENT 18: PERCEPTRON IRIS CLASSIFICATION")

    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2,
        random_state=42, stratify=iris.target
    )

    model = make_pipeline(
        StandardScaler(),
        Perceptron(max_iter=1000, eta0=0.1, random_state=42)
    )
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("Predicted classes:", pred)


# ------------------------------------------------------------
# EXPERIMENT 19: NAIVE BAYES BANK LOAN PREDICTION
# ------------------------------------------------------------
def experiment_19_bank_loan_naive_bayes():
    print("\nEXPERIMENT 19: BANK LOAN NAIVE BAYES")

    # Illustrative data only; not suitable for real loan decisions.
    data = pd.DataFrame({
        "Income": [30000, 50000, 20000, 60000, 45000,
                   25000, 70000, 35000, 80000, 40000,
                   55000, 28000, 65000, 32000, 75000],
        "Credit_History": [1, 1, 0, 1, 1, 0, 1, 0, 1, 1,
                           1, 0, 1, 0, 1],
        "Loan_Amount": [100000, 150000, 80000, 200000, 120000,
                        70000, 250000, 90000, 300000, 110000,
                        140000, 75000, 220000, 85000, 260000],
        "Approved": [1, 1, 0, 1, 1, 0, 1, 0, 1, 1,
                     1, 0, 1, 0, 1]
    })

    X = data[["Income", "Credit_History", "Loan_Amount"]]
    y = data["Approved"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = GaussianNB()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    applicant = pd.DataFrame([{
        "Income": 50000, "Credit_History": 1, "Loan_Amount": 120000
    }])

    result = model.predict(applicant)[0]
    print("Accuracy:", accuracy_score(y_test, pred))
    print("Loan status:", "Approved" if result == 1 else "Rejected")


# ------------------------------------------------------------
# EXPERIMENT 20: FUTURE SALES PREDICTION
# ------------------------------------------------------------
def experiment_20_future_sales_prediction():
    print("\nEXPERIMENT 20: FUTURE SALES PREDICTION")

    months = np.array([1, 2, 3, 4, 5, 6]).reshape(-1, 1)
    sales = np.array([100, 120, 130, 150, 170, 190])

    model = LinearRegression()
    model.fit(months, sales)

    future_months = np.array([7, 8, 9]).reshape(-1, 1)
    predictions = model.predict(future_months)

    for month, sale in zip(future_months.flatten(), predictions):
        print("Month", month, "Predicted sales:", round(sale, 2))

    fitted = model.predict(months)
    print("Training MSE:", mean_squared_error(sales, fitted))


# ------------------------------------------------------------
# RUN EXPERIMENTS
# ------------------------------------------------------------
if __name__ == "__main__":
    # Uncomment ONE experiment at a time to run it.

    # experiment_01_find_s()
    # experiment_02_candidate_elimination()
    # experiment_03_id3_decision_tree()
    # experiment_04_ann_backpropagation()
    # experiment_05_knn()
    # experiment_06_naive_bayes()
    # experiment_07_logistic_regression()
    # experiment_08_linear_regression()
    # experiment_09_linear_vs_polynomial()
    # experiment_10_expectation_maximization()
    # experiment_11_credit_score_classification()
    # experiment_12_iris_knn()
    # experiment_13_car_price_prediction()
    # experiment_14_house_price_prediction()
    # experiment_15_iris_naive_bayes()
    # experiment_16_compare_classifiers()
    # experiment_17_mobile_price_prediction()
    # experiment_18_perceptron_iris()
    # experiment_19_bank_loan_naive_bayes()
    # experiment_20_future_sales_prediction()

    print("ITA06: 20 experiment programs are ready.")
    print("Uncomment the experiment function you want to run.")
