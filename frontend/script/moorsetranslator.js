// Fetch Morse code from the server
async function fetchMorseCode() {
  try {
    const response = await fetch("http://127.0.0.1:5000/get_morse");
    const data = await response.json();
    document.getElementById("morseCode").textContent = data.morse;
  } catch (error) {
    document.getElementById("morseCode").textContent =
      "Error loading Morse code.";
  }
}

// Check user translation
document.getElementById("checkButton").addEventListener("click", async () => {
  const textInput = document.getElementById("textInput").value;
  const resultElement = document.getElementById("result");

  try {
    const response = await fetch("http://127.0.0.1:5000/check_translation", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ text: textInput }),
    });

    const data = await response.json();

    if (response.ok) {
      if (data.result === "Correct Answer") {
        resultElement.textContent = data.result;
        resultElement.style.color = "green"; // Correct answer in green
      } else {
        resultElement.textContent = data.result;
        resultElement.style.color = "red"; // Incorrect answer in red
      }
    } else {
      resultElement.textContent = data.error;
      resultElement.style.color = "red"; // Errors in red
    }
  } catch (error) {
    resultElement.textContent = "An error occurred. Please try again.";
    resultElement.style.color = "red";
  }
});

// Load Morse code on page load
fetchMorseCode();
