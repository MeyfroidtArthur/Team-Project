document.addEventListener("DOMContentLoaded", function () {
  // Extract the 'groepsnaam' from the URL query parameters
  const urlParams = new URLSearchParams(window.location.search);
  const groepsnaam = urlParams.get("groepsnaam");

  // Find the element where the groepsnaam should be displayed using class (if that's the case)
  const groepsnaamDisplay = document.querySelector(".c-timer__name");

  // Check if the element and groepsnaam are valid before trying to set the text
  if (groepsnaamDisplay && groepsnaam) {
    groepsnaamDisplay.textContent = `Groepsnaam: ${groepsnaam}`;
  } else {
    console.warn("Groepsnaam parameter or display element is missing");
  }
});
