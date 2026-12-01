const restaurantName = document.getElementById("restaurantName");
const foodQuality = document.getElementById("foodQuality");
const serviceQuality = document.getElementById("serviceQuality");
const cleanliness = document.getElementById("cleanliness"); 
const waitingTime = document.getElementById("waitingTime");
const predictionResult = document.getElementById("predictionResult"); 
const errorMessage = document.getElementById("errorMessage");
document.getElementById("predictButton").addEventListener("click", function () {
errorMessage.textContent = "";
predictionResult.textContent = "Your result will appear here.";

if (restaurantName.value === "" ||
    foodQuality.value === "" ||
    serviceQuality.value === "" ||
    cleanliness.value === "" ||
    waitingTime.value === "") {

    errorMessage.textContent = "Please fill in all fields.";
    return;
}

const food = Number(foodQuality.value);
const service = Number(serviceQuality.value);
const clean = Number(cleanliness.value);
const time = Number(waitingTime.value);

if (food < 1 || food > 5 ||
    service < 1 || service > 5 ||
    clean < 1 || clean > 5) {

    errorMessage.textContent = "Ratings must be between 1 and 5.";
    return;
}

if (time < 0) {
    errorMessage.textContent = "Waiting time cannot be negative.";
    return;
}

const Average_ratings = (food + service + clean) / 3;

if (Average_ratings > 3.6 && time < 16) {
    predictionResult.textContent = "High Satisfaction";

} else if (Average_ratings > 2.5 && time < 31) {
    predictionResult.textContent = "Medium Satisfaction";

} else {
    predictionResult.textContent = "Low Satisfaction";
}
});