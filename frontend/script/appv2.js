const lanIP = `${window.location.hostname}:5000`;
const websiteurl = `${window.location.hostname}`;
const SessionId = new URLSearchParams(window.location.search).get("SessionId");

const Instellingen = (data) => {
  window.location.href = `instellingen.html?SessionId=${data.SessionId}`;
};

const ListenTo = () => {
  const Confirm = document.querySelector(".js-btn");
  Confirm.addEventListener("click", function () {
    const GroepsnaamElement = document.querySelector(".js-groepsnaam");
    if (GroepsnaamElement) {
      const Groepsnaam = GroepsnaamElement.value;
      const url = `http://${lanIP}/api/v1/session`;
      const newSession = JSON.stringify({ groepsnaam: Groepsnaam });
      // Ensure handleData is called correctly
      handleData(
        url,
        Instellingen,
        (error) => {
          console.error("Error creating session:", error);
        },
        "POST",
        newSession
      );
    } else {
      console.error("Element with class .js-groepsnaam not found!");
    }
  });
};
const GetSession = () => {
  const url = `http://${lanIP}/api/v1/session/${SessionId}`;
  handleData(url, ShowSession, (error) => {
    console.error("Error fetching session:", error);
  });
};

const ShowSession = (data) => {
  let seconds = 0;
  let minutes = 0;
  let timerInterval;
  
  function updateClock() {
      seconds++;
      if (seconds >= 60) {
          seconds = 0;
          minutes++;
      }
  
      const formattedTime = `${minutes}:${seconds < 10 ? '0' + seconds : seconds}`;
      document.querySelector('.js-timer').textContent = formattedTime;
  }
  
  function startTimer() {
      timerInterval = setInterval(updateClock, 1000); // Update every second
  }
  
  // To start the timer:
  startTimer();
  
};

const init = () => {
  console.log("JavaScript loaded");
  if (document.querySelector(".js-start")) {
    ListenTo();
  }
  if (document.querySelector(".js-instellingen")) {
    GetSession();
  }
};

document.addEventListener("DOMContentLoaded", init);
