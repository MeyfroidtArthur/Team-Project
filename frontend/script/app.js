document.addEventListener("DOMContentLoaded", function () {
  const confirmButton = document.querySelector(".js-btn"); // Updated class to match the HTML structure
  const groepsnaamInput = document.querySelector(".js-groepsnaam"); // Corrected selector
  const errorDiv = document.getElementById("errordivID");

  // Check if confirmButton exists before adding event listener
  if (!confirmButton) {
    displayError("Confirm button not found!");
    return;
  }

  // Callback function for successful response
  const onSuccess = function (response) {
    // Check the response from the server
    if (response.success) {
      // Redirect to 'instellingen.html' with the group name as a query parameter
      const groepsnaam = groepsnaamInput.value.trim();
      window.location.href = `instellingen.html?groepsnaam=${encodeURIComponent(
        groepsnaam
      )}`;
    } else {
      displayError(`Error: ${response.message}`);
    }
  };

  // Callback function for error handling
  const onError = function (error) {
    console.error("Error:", error);
    displayError("Something went wrong with the request!");
  };

  // Function to display error message in the specified div
  const displayError = function (message) {
    errorDiv.innerHTML = `<p class="error-message">${message}</p>`;
    errorDiv.style.display = "block"; // Make the error div visible
  };

  // Attach an event listener to the 'Bevestigen' button
  confirmButton.addEventListener("click", function () {
    const groepsnaam = groepsnaamInput.value.trim();

    // Check if the input is empty
    if (!groepsnaam) {
      displayError("Groepsnaam is verplicht!");
      return;
    }

    // Prepare the data to be sent in the POST request
    const data = { groepsnaam: groepsnaam };

    // Log the data to verify it's correctly formatted
    console.log("Sending data:", JSON.stringify(data));

    // Send the POST request using fetch
    fetch("http://127.0.0.1:5000/session", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    })
      .then((response) => {
        // Ensure the response is in JSON format
        return response.json();
      })
      .then(onSuccess) // Handle the response
      .catch(onError); // Handle any errors
  });
});
