// This ensures the code runs after the DOM is fully loaded
document.addEventListener("DOMContentLoaded", function () {
  // Extract the 'groepsnaam' from the URL query parameters
  const urlParams = new URLSearchParams(window.location.search);
  const groepsnaam = urlParams.get("groepsnaam");

  // Find the element where the groepsnaam should be displayed
  const groepsnaamDisplay = document.getElementById("group-name-display");

  // Check if the element and groepsnaam are valid before trying to set the text
  if (groepsnaamDisplay && groepsnaam) {
    groepsnaamDisplay.textContent = `Groepsnaam: ${groepsnaam}`;
  } else {
    console.warn(
      "Groepsnaam display element or groepsnaam parameter is missing"
    );
  }
});
