document.addEventListener("DOMContentLoaded", function () {
  fetchScoreboard();

  const stopButton = document.querySelector(".c-btn__score");
  if (stopButton) {
    stopButton.addEventListener("click", function () {
      window.location.href = "/frontend/index.html"; // Redirects to the index page
    });
  }

  // Fetch scoreboard data from the backend
  function fetchScoreboard() {
    fetch("http://127.0.0.1:5000/api/v1/scoreboard")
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

      // Validate and format session duration to hh:mm:ss
      const duration = Number(score.sessionDurationInSeconds);
      const formattedDuration = isNaN(duration)
        ? "00:00:00"
        : formatTimeToHHMMSS(duration);

      row.innerHTML = `
        <td class="table__cell">${score.groepName}</td>
        <td class="table__cell">${formattedDuration}</td>
        <td class="table__cell">${score.score}</td>
      `;
      tableBody.appendChild(row);
    });
  }

  // Helper function to format time from seconds to HH:MM:SS
  function formatTimeToHHMMSS(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const remainingSeconds = seconds % 60;

    return `${String(hours).padStart(
      2,
      "0"
    )}:${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`;
  }
});
