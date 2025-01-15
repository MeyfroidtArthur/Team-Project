document.addEventListener("DOMContentLoaded", function () {
  const confirmButton = document.querySelector(".c-btn");
  const groepsnaamInput = document.getElementById("groepsnaam");

  // Check if confirmButton exists before adding event listener
  if (!confirmButton) {
    console.error("Confirm button not found!");
    return;
  }

  // Callback function for successful response
  const onSuccess = function (response) {
    if (response.success) {
      // Redirect to 'instellingen.html' with the group name as a query parameter
      const groepsnaam = groepsnaamInput.value.trim();
      window.location.href = `instellingen.html?groepsnaam=${encodeURIComponent(
        groepsnaam
      )}`;
    } else {
      alert(`Error: ${response.message}`);
    }
  };

  // Callback function for error handling
  const onError = function () {
    alert("Something went wrong!");
  };

  // Attach an event listener to the 'Bevestigen' button
  confirmButton.addEventListener("click", function () {
    const groepsnaam = groepsnaamInput.value.trim();

    // Check if the input is empty
    if (!groepsnaam) {
      alert("Groepsnaam is verplicht!");
      return;
    }

    // Prepare the data to be sent in the POST request
    const data = {
      groepsnaam: groepsnaam,
    };

    // Send the POST request using fetch
    fetch("http://127.0.0.1:5000/session", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    })
      .then((response) => response.json())
      .then(onSuccess)
      .catch(onError);
  });
});
