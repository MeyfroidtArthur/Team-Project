document.addEventListener("DOMContentLoaded", function () {
  fetchScoreboard();

      const stopButton = document.querySelector(".c-btn__score");
      if (stopButton) {
        stopButton.addEventListener("click", function () {
          window.location.href = "/frontend/index.html"; // Verwijst naar de indexpagina
        });
      }


  // Fetch scoreboard data from the backend
  function fetchScoreboard() {
    fetch("http://127.0.0.1:5000/scoreboard")
      .then((response) => response.json())
      .then((data) => {
        if (data.Scores) {
          populateScoreboard(data.Scores);
        } else {
          console.error("No scores available.");
        }
      })
      .catch((error) => {
        console.error("Error fetching scoreboard:", error);
      });
  }

  // Function to populate the scoreboard table
  function populateScoreboard(scores) {
    const tableBody = document.querySelector(".table__body");
    tableBody.innerHTML = ""; // Clear existing rows

    scores.forEach((score) => {
      const row = document.createElement("tr");
      row.classList.add("table__row");

      row.innerHTML = `
                <td class="table__cell">${score.groepName}</td>
                <td class="table__cell">${formatTime(
                  score.sessionDurationInSeconds
                )}</td>
                <td class="table__cell">${score.score}</td>
            `;
      tableBody.appendChild(row);
    });
  }

  // Helper function to format time from seconds to MM:SS
  function formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${String(minutes).padStart(
      2,
      "0"
    )}:${String(remainingSeconds).padStart(2, "0")}`;
  }
});
