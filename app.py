from flask import Flask, render_template, request, jsonify
import math
import joblib
from flask_sqlalchemy import SQLAlchemy
app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurants.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
pipeline = joblib.load("restaurant_pipeline.joblib")

class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    restaurant_name = db.Column(db.String(100), nullable=False)
    food_quality = db.Column(db.Integer, nullable=False)
    service_quality = db.Column(db.Integer, nullable=False)
    cleanliness = db.Column(db.Integer, nullable=False)
    waiting_time = db.Column(db.Float, nullable=False)
    satisfaction = db.Column(db.String(20), nullable=False)


with app.app_context():
    db.create_all()

    # Health Endpoint
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "Restaurant Prediction API is running"
    }), 200

# Predict Endpoint
@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True)


    # Check JSON
    if not isinstance(data, dict):
        return jsonify({
            "error": "Request must contain valid JSON"
        }), 400

    required_features = [
        "food_quality",
        "service_quality",
        "cleanliness",
        "waiting_time"
    ]

    # Check missing features
    missing = [
        feature for feature in required_features
        if feature not in data
    ]

    if missing:
        return jsonify({
            "error": "Missing required features",
            "missing_features": missing
        }), 400

    # Validate numeric values
    values = {}

    for feature in required_features:
        value = data[feature]

        if isinstance(value, bool):
            return jsonify({
                "error": f"{feature} must be numeric"
            }), 400

        try:
            value = float(value)
        except (ValueError, TypeError):
            return jsonify({
                "error": f"{feature} must be numeric"
            }), 400

        if not math.isfinite(value):
            return jsonify({
                "error": f"{feature} must be finite"
            }), 400

        values[feature] = value

    # Validate feature ranges
    for feature in [
        "food_quality",
        "service_quality",
        "cleanliness"
    ]:
        if not 1 <= values[feature] <= 5:
            return jsonify({
                "error": f"{feature} must be between 1 and 5"
            }), 400

    if not 0 <= values["waiting_time"] <= 60:
        return jsonify({
            "error": "waiting_time must be between 0 and 60"
        }), 400

    # Predict using trained model
    features = [[
        values["food_quality"],
        values["service_quality"],
        values["cleanliness"],
        values["waiting_time"]
    ]]

    prediction = str(pipeline.predict(features)[0])
    result = prediction

    return jsonify({
        "prediction": result
    }), 200
   

    error_message = None
    prediction_result = None

    if request.method == "POST":
        restaurant_name = request.form.get("restaurantName", "").strip()
        food = request.form.get("foodQuality", "").strip()
        service = request.form.get("serviceQuality", "").strip()
        cleanliness = request.form.get("cleanliness", "").strip()
        waiting_time = request.form.get("waitingTime", "").strip()

        if not restaurant_name or not food or not service or not cleanliness or not waiting_time:
            error_message = "Error: All fields are required."
        else:
            try:
                food_val = float(food)
                service_val = float(service)
                cleanliness_val = float(cleanliness)
                waiting_val = float(waiting_time)

                if not (1 <= food_val <= 5 and 1 <= service_val <= 5 and 1 <= cleanliness_val <= 5):
                    error_message = "Error: Ratings (Food, Service, Cleanliness) must be between 1 and 5."
                elif waiting_val < 0:
                    error_message = "Error: Waiting time cannot be negative."
                else:
                    prediction = pipeline.predict([
                       [food_val, service_val, cleanliness_val, waiting_val]
                   ])[0]

                    prediction_result = "Predicted Satisfaction: " + str(prediction)
                    record = Restaurant(
                         restaurant_name=restaurant_name,
                         food_quality=food_val,
                         service_quality=service_val,
                         cleanliness=cleanliness_val,
                         waiting_time=waiting_val,
                         satisfaction=str(prediction)
                    )

                    db.session.add(record)
                    db.session.commit()

            except ValueError:
                error_message = "Error: Please enter valid numeric values."

    restaurants = Restaurant.query.all()

    return render_template(
        "index.html",
       restaurants=restaurants,
       error_message=error_message,
       prediction_result=prediction_result
  )
 

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    app.run(debug=True)