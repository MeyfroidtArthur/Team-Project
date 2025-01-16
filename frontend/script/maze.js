document.addEventListener("DOMContentLoaded", async function () {
  try {
    const mazeResponse = await fetch("http://127.0.0.1:5000/maze"); // Fetch maze from Flask API
    const mazeData = await mazeResponse.json();
    const mazeElement = document.getElementById("maze");
    mazeElement.innerText = mazeData.maze; // Display maze in the <pre> tag
  } catch (error) {
    console.error("Error fetching maze:", error);
  }
});

// Handle the form submission and validate the code
document.getElementById("code-form").onsubmit = async function (e) {
  e.preventDefault();
  const code = document.getElementById("code").value;
  try {
    const response = await fetch("http://127.0.0.1:5000/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    const data = await response.json();

    // Check if the response is as expected
    console.log("Response from server:", data);

    const responseDiv = document.getElementById("response");
    responseDiv.innerText = data.message;

    if (data.status === "success") {
      responseDiv.style.color = "#4CAF50"; // Green color for success
    } else {
      responseDiv.style.color = "#e74c3c"; // Red color for error
    }

    // Reset the form after submission
    document.getElementById("code-form").reset();
  } catch (error) {
    console.error("Error submitting code:", error);
    const responseDiv = document.getElementById("response");
    responseDiv.innerText =
      "There was an error processing your request. Please try again.";
    responseDiv.style.color = "#e74c3c"; // Red color for error
  }
};
