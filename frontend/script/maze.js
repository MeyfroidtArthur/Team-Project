document.addEventListener("DOMContentLoaded", function () {
  const mazeElement = document.getElementById("maze");
  const codeInput = document.getElementById("code");
  const codeForm = document.getElementById("code-form");
  const responseElement = document.getElementById("response");

  let mazeData = null;
  let currentSeed = null; // Store the current seed

  // Fetch the maze from the backend API
  async function fetchMaze() {
    try {
      const response = await fetch(`http://127.0.0.1:5000/api/v1/maze`);
      const data = await response.json();
      mazeData = data.maze;
      currentSeed = data.seed; // Save the seed for later validation
      renderMaze(mazeData);
    } catch (error) {
      console.error("Error fetching maze:", error);
      responseElement.textContent = "Failed to load maze. Please try again.";
      responseElement.style.color = "red";
    }
  }

  // Render the maze on the screen
  function renderMaze(maze) {
    const mazeRows = maze.split("\n");
    mazeElement.innerHTML = ""; // Clear the maze element before rendering

    mazeRows.forEach((row) => {
      const rowDiv = document.createElement("div");
      rowDiv.classList.add("maze-row"); // Optional: Add a class for styling rows

      row.split("").forEach((cell) => {
        const cellDiv = document.createElement("div");
        cellDiv.classList.add("maze-cell"); // Add a general cell class for styling
        const p = document.createElement("p");

        if (cell === "E") {
          cellDiv.classList.add("entry");
          p.textContent = "E"; // Entry
        } else if (cell === "X") {
          cellDiv.classList.add("exit");
          p.textContent = "X"; // Exit
        } else if (cell === "█") {
          cellDiv.classList.add("wall");
          p.textContent = ""; // Wall
        } else {
          cellDiv.classList.add("path");
          p.textContent = cell; // Number on the path
        }

        cellDiv.appendChild(p);
        rowDiv.appendChild(cellDiv);
      });

      mazeElement.appendChild(rowDiv);
    });
  }

  // Handle code submission
  codeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const userCode = codeInput.value.trim();

    if (!userCode) {
      responseElement.textContent = "Please enter a code!";
      responseElement.style.color = "red";
      return;
    }

    try {
      const response = await fetch("http://127.0.0.1:5000/api/v1/validate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ code: userCode, seed: currentSeed }), // Send seed for validation
      });

      const data = await response.json();
      if (data.status === "success") {
        responseElement.textContent = "Correct code! Well done!";
        responseElement.style.color = "green";
      } else {
        responseElement.textContent = "Incorrect code. Try again.";
        responseElement.style.color = "red";
      }
    } catch (error) {
      console.error("Error validating code:", error);
      responseElement.textContent = "An error occurred. Please try again.";
      responseElement.style.color = "red";
    }
  });

  // Fetch the maze when the page loads
  fetchMaze();
});
