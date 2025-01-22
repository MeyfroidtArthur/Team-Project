let currentLevel = 1;
let currentNumber = "";
let displayTime = 3;
let isGameOver = false;
let gameWon = false;
function showNumber() {
  if (isGameOver) return;

  fetch("http://127.0.0.1:5000/api/v1/get_number")
    .then((response) => response.json())
    .then((data) => {
      if (data.game_over) {
        if (data.won) {
          document.getElementById("feedback").textContent =
            "You win! Congratulations!";
        } else {
          document.getElementById("feedback").textContent =
            "Game Over! You reached Level " + currentLevel;
        }
        isGameOver = true;
        return;
      }

      currentLevel = data.level;
      currentNumber = data.number;
      displayTime = data.display_time;

      document.getElementById("level").textContent = "Level: " + currentLevel;
      document.getElementById("number-display").textContent = currentNumber;

      // Disable input during number display
      document.getElementById("user-input").disabled = true;
      document.getElementById("submit-button").disabled = true;

      setTimeout(() => {
        document.getElementById("number-display").textContent = "";

        // Enable input after number disappears
        document.getElementById("user-input").disabled = false;
        document.getElementById("submit-button").disabled = false;
      }, displayTime * 1000);
    });
}

function submitAnswer() {
  const userInput = document.getElementById("user-input").value;

  fetch("http://127.0.0.1:5000/api/v1/check_answer", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ user_input: userInput }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.correct) {
        document.getElementById("feedback").textContent =
          "Correct! Moving to the next level.";
        setTimeout(() => {
          showNumber();
        }, 1000);
      } else {
        document.getElementById("feedback").textContent =
          "Incorrect! Game over! You reached Level " + currentLevel;
        isGameOver = true;
      }

      // Clear the input field after each check
      document.getElementById("user-input").value = "";
    });
}

window.onload = showNumber;

