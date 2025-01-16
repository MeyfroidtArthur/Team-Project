document.addEventListener("DOMContentLoaded", function () {
  // Extract the 'groepsnaam' from the URL query parameters
  const urlParams = new URLSearchParams(window.location.search);
  const groepsnaam = urlParams.get("groepsnaam");

  // Retrieve 'groepsnaam' from local storage if not present in the URL
  let storedGroepsnaam = localStorage.getItem("groepsnaam");

  if (groepsnaam) {
    // Update local storage with the new 'groepsnaam' from URL
    localStorage.setItem("groepsnaam", groepsnaam);
    storedGroepsnaam = groepsnaam; // Use the most recent value
  }

  // Find the element where the groepsnaam should be displayed using class
  const groepsnaamDisplay = document.querySelector(".c-bold");

  // Check if the element is valid and set the text
  if (groepsnaamDisplay && storedGroepsnaam) {
    groepsnaamDisplay.textContent = `Groepsnaam: ${storedGroepsnaam}`;
  } else if (!storedGroepsnaam) {
    console.warn("No groepsnaam found in the URL or local storage");
  }
});
