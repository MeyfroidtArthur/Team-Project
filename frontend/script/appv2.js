const websiteurl = `${window.location.hostname}`;
const SessionId = new URLSearchParams(window.location.search).get("SessionId");
const lanIP = `${window.location.hostname}:5000`;
const socketio = io(lanIP);
const popupOverlay = document.querySelector(".js-popup-overlay");
const popup = document.querySelector(".js-popup");
const backButton = document.querySelector(".js-back-button");
const confirmButton = document.querySelector(".js-confirm-button");
const hintButton = document.querySelector(".js-hint-button");
const gameHints = {
  1: "Het antwoord zit in het woord ORION.",
  2: "Gebruik je kennis van sterren om het juiste pad te vinden.",
  3: "Zoek naar verborgen cijfers in de kamer en combineer ze.",
  // Voeg hier meer hints toe voor andere games
};
let gamegoing = false;
let hartslag = {}
let gamedone = true;
let game = 0;
let games = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];
let antwoord = "";
let antwoordSpeler = "";
let fases = [];
let fase = 0;
let dataget = false;
let difficulty = 0;
let show = false;
let wrong = false;
let Startgametime;
let punten = 0;
let roundpoints = 0;

const Instellingen = (data) => {
  window.location.href = `instellingen.html?SessionId=${data.SessionId}`;
};
const ListenTo = () => {
  const Confirm = document.querySelector(".js-btn");
  const GroepsnaamElement = document.querySelector(".js-groepsnaam");
  let ErrorDiv = document.querySelector(".js-errorDivID");
  GroepsnaamElement.addEventListener("input", function () {
    ErrorDiv = document.querySelector(".js-errorDivID");
    if (GroepsnaamElement.value && ErrorDiv) {
      ErrorDiv.remove();
    }
  });
  Confirm.addEventListener("click", function () {
    ErrorDiv = document.querySelector(".js-errorDivID");
    if (GroepsnaamElement) {
      const Groepsnaam = GroepsnaamElement.value;
      if (!Groepsnaam) {
        if (!ErrorDiv) {
          const pElement = document.querySelector(".js-groepsnaam");
          const divElement = document.createElement("p");
          divElement.className = "js-errorDivID c-errordivID";
          pElement.parentNode.insertBefore(divElement, pElement.nextSibling);
          ErrorDiv = document.querySelector(".js-errorDivID");
        }
        ErrorDiv.innerHTML = `Dit veld mag niet leeg zijn`;
      } else {
        const url = `http://${lanIP}/api/v1/session`;
        handleData(url, CreateUser, null, "GET");
      }
    } else {
      console.error("Element with class .js-groepsnaam not found!");
    }
  });
};

const CreateUser = (data) => {
  const GroepsnaamElement = document.querySelector(".js-groepsnaam");
  let ErrorDiv = document.querySelector(".js-errorDivID");
  const Groepsnaam = GroepsnaamElement.value;
  let NameExist = false;
  for (const session of data.Sessions) {
    if (session.groepName == Groepsnaam) {
      if (!ErrorDiv) {
        const pElement = document.querySelector(".js-groepsnaam");
        const divElement = document.createElement("p");
        divElement.className = "js-errorDivID c-errordivID";
        pElement.parentNode.insertBefore(divElement, pElement.nextSibling);
        ErrorDiv = document.querySelector(".js-errorDivID");
      }
      ErrorDiv.innerHTML = `<p class="error-message">Deze groepsnaam bestaat al</p>`;
      NameExist = true;
    }
  }
  if (!NameExist == true) {
    const url = `http://${lanIP}/api/v1/session`;
    const newSession = JSON.stringify({ groepsnaam: Groepsnaam });
    handleData(
      url,
      Instellingen,
      (error) => {
        console.error("Error making session:", error);
      },
      "POST",
      newSession
    );
  }
};

const GetSession = () => {
  console.log(SessionId)
  const url = `http://${lanIP}/api/v1/session/${SessionId}`;
  handleData(url, ShowSession, (error) => {
    console.error("Error fetching session:", error);
  }, 'GET');
};

const ShowSession = (data) => {
  const GroepsnaamElement = document.querySelector(".js-groepsnaam");
  const Groepsnaam = data.groepName;
  difficulty = data.moeilijkheid;
  if (document.querySelector('.js-games') && document.querySelector('.js-instellingen')) {
  GroepsnaamElement.innerHTML = Groepsnaam;
  }
};

const BluetoothDevices = () => {
  let devicesContainer = document.querySelector(".js-form__player");
  socketio.on("B2F_Found_Devices", (data) => {
    let existingdevcies = [];
    if (devicesContainer) {
      const devicesnow = devicesContainer.querySelectorAll(".js-device");
      for (const device of devicesnow) {
        existingdevcies.push(parseInt(device.dataset.deviceid, 10));
      }
    }
    // Process found devices
    let devices = "";
    let devicesfound = [];

    for (const device of data) {
      devicesfound.push(device.deviceID);
      if (!existingdevcies.includes(device.deviceID)) {
        devices += `<label class="js-device c-form__player--container" for="${device.deviceID}" data-deviceID="${device.deviceID}">
                      <input class="c-form__player--checkbox" id="${device.deviceID}" type="checkbox" name="players" value="${device.name}">
                      <p class="c-form__player--circle">${device.name}</p>
                    </label>`;
      }
    }

    // Append new devices to the existing ones
    if (devices) {
      if (!devicesContainer) {
        const pElement = document.querySelector(".c-loadbar__text");
        const divElement = document.createElement("div");
        divElement.className = "c-form__player js-form__player";
        pElement.parentNode.insertBefore(divElement, pElement);
        devicesContainer = document.querySelector(".js-form__player");
      }
      devicesContainer.insertAdjacentHTML("beforeend", devices);
    }

    // Remove missing devices
    const missingIDs = existingdevcies.filter(
      (id) => !devicesfound.includes(id)
    );
    for (const id of missingIDs) {
      const device = devicesContainer.querySelector(
        `.js-device[data-deviceid="${id}"]`
      );
      if (device) device.remove();
    }
  });
};

const ListenToStart = () => {
  const startgame = document.querySelector(".js-start__game");
  startgame.addEventListener("click", function () {
    const devicesContainer = document.querySelector(".js-form__player");
    const device = document.querySelector(".js-device");

    if (device) {
      const devices = devicesContainer.querySelectorAll(".js-device");
      let players = [];
      for (const device of devices) {
        const checkbox = device.querySelector("input[type='checkbox']");
        if (checkbox.checked) {
          players.push(parseInt(device.dataset.deviceid));
        }
      }
      const selectedRadio = document.querySelector(
        'input[name="difficulty"]:checked'
      );
      if (players.length < 2) {
        alert("Selecteer minstens 2 spelers");
      } else {
        socketio.emit("B2F_Scanning_Stop");
        const urlsession = `http://${lanIP}/api/v1/session/${SessionId}`;
        const startsession = JSON.stringify({
          moeilijkheid: selectedRadio.value,
          fase: "start"
        });
        handleData(
          urlsession,
          HandleDataPlace,
          (error) => {
            console.error("Error starting game:", error);
          },
          "PUT",
          startsession
        );
        const devicesession = `http://${lanIP}/api/v1/devices`;
        for (const player of players) {
          const creategamedevice = JSON.stringify({
            sessionID: SessionId,
            deviceID: player
          });
          handleData(
            devicesession,
            HandleDataPlace,
            (error) => {
              console.error("Error creating game device:", error);
            },
            "POST",
            creategamedevice
          );
        }
        players = [...new Set(players)];
        socketio.emit("BF2_Playing_Devices", { players: players });
        const loadingDiv = document.querySelector(".c-loading__back");
        loadingDiv.classList.remove('hidden');
        loadingDiv.classList.add('show-flex');


        socketio.on("BF2_Devices_Connected", (data) => {
          window.location.href = `game.html?SessionId=${SessionId}`;
        });

      }
    } else {
      alert("Selecteer minstens 2 spelers");
    }
  });
};

const HandleDataPlace = (data) => { };

const ListenToHeart = (devices) => {
  let spelerdevices = "";
  let spelerdeviceschoose = "";
  for (const device of devices.Devices) {
    spelerdevices += `<div class="c-footer__player">
            <p class="c-bold--player">${device.name}</p>
            <div data-hartslagID ="${device.deviceID}" class="c-heartrate">
                <p data-hartslag="${device.deviceID}" class="c-heartrate__bpm">0 bpm</p>
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path
                        d="M10 17.5C10 17.5 1.875 13.125 1.875 7.96875C1.875 6.84987 2.31947 5.77681 3.11064 4.98564C3.90181 4.19447 4.97487 3.75 6.09375 3.75C7.85859 3.75 9.37031 4.71172 10 6.25C10.6297 4.71172 12.1414 3.75 13.9062 3.75C15.0251 3.75 16.0982 4.19447 16.8894 4.98564C17.6805 5.77681 18.125 6.84987 18.125 7.96875C18.125 13.125 10 17.5 10 17.5Z"
                        stroke="#000000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
            </div>
        </div>`;
    hartslag[device.deviceID] = 0;
    spelerdeviceschoose += `<div class="c-radio__player"><input type="radio" id="${device.name}" name="player" value="${device.deviceID}"><label for="${device.name}" class="c-radio__label">${device.name}</label></div>`
  }
  const speler = document.querySelector(".c-footer");
  const spelerchoose = document.querySelector(".js-radio__players");
  spelerchoose.innerHTML = spelerdeviceschoose;
  speler.innerHTML = spelerdevices;

  socketio.on("BF2_HeartRate", (data) => {
    const bpm = document.querySelector(`[data-hartslag="${data.Device}"]`);
    hartslag[data.Device] = data.Heart_rate;
    bpm.innerHTML = `${data.Heart_rate} bpm`;
    SelectGame();
  });
  document.querySelector(".js-stop").addEventListener("click", function () {
    socketio.emit("BF2_Connect_Stop");
  });
};

const showHint = () => {
  popupOverlay.style.display = "block";
  popup.style.display = "block";
};

const closePopup = () => {
  popupOverlay.style.display = "none";
  popup.style.display = "none";
};

// Add the hint functionality to the js-games section
const addHint = () => {
  console.log("adding hint function");

  // Initialize the popup for hint functionality if in the games section
  if (document.querySelector(".js-games")) {
    if (hintButton) {
      hintButton.addEventListener("click", () => {
        showHint();
      });
    }

    if (backButton) {
      backButton.addEventListener("click", () => {
        closePopup();
      });
    }

    if (confirmButton) {
      confirmButton.addEventListener("click", () => {
        const popupContent = popup.querySelector(".c-popup__content");
        const hint = gameHints[SessionId];
        popupContent.innerHTML = `
          <h2>Hier is je hint!</h2>
          <p>${hint}</p>
          <button class="c-btn__hint--pop-up js-close-popup">Sluiten</button>
        `;

        // Close the popup when the "Sluiten" button is clicked
        const closePopupButton = popup.querySelector(".js-close-popup");
        closePopupButton.addEventListener("click", () => {
          closePopup();
        });
      });
    }

    if (popupOverlay) {
      popupOverlay.addEventListener("click", () => {
        closePopup();
      });
    }
  }
};

// Show hint when the hint button is clicked
if (hintButton) {
  hintButton.addEventListener("click", () => {
    showHint();
  });
}

// Close popup without showing a hint when the back button is clicked
if (backButton) {
  backButton.addEventListener("click", () => {
    closePopup();
  });
}

// Show the hint content and close the popup after showing it
if (confirmButton) {
  confirmButton.addEventListener("click", () => {
    const popupContent = popup.querySelector(".c-popup__content");
    popupContent.innerHTML = `
      <h2>Hier is je hint!</h2>
       <p>${hint}</p>
      <button class="c-btn__hint--pop-up js-close-popup">Sluiten</button>
    `;

    // Close the popup when the "Sluiten" button is clicked
    const closePopupButton = popup.querySelector(".js-close-popup");
    closePopupButton.addEventListener("click", () => {
      closePopup();
    });
  });
}

// Close popup when the overlay is clicked
if (popupOverlay) {
  popupOverlay.addEventListener("click", () => {
    closePopup();
  });
};

const GetDevicesGame = () => {
  const url = `http://${lanIP}/api/v1/devicesgame/${SessionId}`;
  handleData(url, ListenToHeart, (error) => {
    console.error("Error fetching devices:", error);
  });
};

const StartTimer = () => {
  let time = 0;
  let timer = document.querySelector(".js-timer");
  const interval = setInterval(() => {
    time++;
    let minutes = Math.floor(time / 60);
    let seconds = time % 60;
    if (seconds < 10) {
      seconds = `0${seconds}`;
    }
    timer.innerHTML = `${minutes}:${seconds}`;
  }, 1000);
};

const MorseCode = (data) => {
  antwoord = data.antwoord.toLowerCase();
  console.log(antwoord);
  const morse = document.querySelector(".js-morscode");
  morse.innerHTML = data.morse;
  dataget = true;
}

const ShowPoints = (data) => {
  const points = document.querySelector(".js-points");
  if (data.score !== undefined) {
    punten += data.score;
  } else if (typeof data === 'number') {
    punten += data;
  }
  points.innerHTML = punten;
}
const CreatePoints = (GameID, Maxpunten, Endgametime) => {
  const url = `http://${lanIP}/api/v1/calculate_score`;
  const points = JSON.stringify({ starttijd: Startgametime, eindtijd: Endgametime, sessionID: SessionId, gameID: GameID, maxpunten: Maxpunten });
  handleData(url, ShowPoints, (error) => {
    console.error("Error making points:", error)
  }, "POST", points);
}

const SelectGame = () => {
  if (gamedone == true) {
    let currentGameElement;
    if (game == 4 || game == 5) {
      currentGameElement = document.querySelector(`[data-game="${game}b"]`);
    }
    else if (game == 1) {
      currentGameElement = document.querySelector(`[data-game="1"]`);
    }
    else {
      currentGameElement = document.querySelector(`[data-game="${game}"]`);
    }
    console.log(currentGameElement);
    if (currentGameElement) {
      currentGameElement.classList.remove('fadeInFlex');
      currentGameElement.classList.add('fadeOutFlex');
      setTimeout(() => {
        currentGameElement.classList.add('u-game__hidden');
      }, 1000); // Match the duration of the fadeOutFlex animation
    }
    game += 1;
    const nextGameElement = document.querySelector(`[data-game="${game}"]`);
    if (nextGameElement) {
      nextGameElement.classList.remove('u-game__hidden', 'fadeOutFlex');
      nextGameElement.classList.add('fadeInFlex');
    }

    const progressBar = document.querySelector(`.c-progressbar__bar[data-GameDone="${game}"]`);
    if (progressBar) {
      progressBar.classList.add('c-progressbar__bar--checked');
    }
    gamedone = false;
  }
  switch (game) {
    case 1:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      }
      else {
        Game0();
      }

      break;
    case 2:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        const url = `http://${lanIP}/api/v1/morse`;
        handleData(url, MorseCode, (error) => {
          console.error("Error fetching morse:", error), 'GET';
        })
      }
      if (dataget == true) {

        Game1();
      }
      break;
    case 3:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      }
      else {
        Game2();
      }
      break;
    case 4:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        fetchMaze();
      }
      else {
        Game3();
      }
      break;
    case 5:
      if (dataget == false) {
        MemoryGame();
        roundpoints = 0;
      }
      else {
        if (show == true) {
          showNumber();
        }
        else {
          if (wrong == false) {
            Game4();
          }
        }
      }

      break;
    case 6:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      }
      else {
        Game5();
      }
      break;
    case 7:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        antwoord = { R: 22, B: 13, G: 8, Y: 11 }
        dataget = true;
      }
      else {
        Game6();
      }
      break;
    case 8:
      if (dataget == false) {
        roundpoints = 0;
        antwoord = "A419J98Y525";
        dataget = true;
      }
      else {
        Game7();
      }
      break;
    case 9:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      }
      else {
        Game8();
      }
      break;
    case 10:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      }
      else {
        Game9();
      }
      break;
  }
}

const showNumber = () => {
  const memoryElement = document.querySelector(`[data-game="${game}b"]`);
  const inputElement = memoryElement.querySelector('input');
  inputElement.value = "";
  const numberElement = document.querySelector(`.js-number`);
  memoryElement.classList.remove('fadeInFlex');
  memoryElement.classList.add('fadeOutFlex');
  setTimeout(() => {
    numberElement.classList.add('u-game__hidden');
  }, 1000);
  numberElement.innerHTML = fases[fase];
  numberElement.classList.remove('u-game__hidden', 'fadeOutFlex');
  numberElement.classList.add('fadeInFlex');
  setTimeout(() => {
    numberElement.classList.remove('fadeInFlex');
    numberElement.classList.add('fadeOutFlex');
    setTimeout(() => {
      numberElement.classList.add('u-game__hidden');
    }, 1000);
    memoryElement.classList.remove('u-game__hidden', 'fadeOutFlex');
    memoryElement.classList.add('fadeInFlex');
  }, 3000);
  show = false;
};

const Game0 = () => {
  const outOfRange = [];

  for (const [id, value] of Object.entries(hartslag)) {
    const element = document.querySelector(`[data-hartslagID="${id}"]`);
    if (value < 110) {
      outOfRange.push({ id, value });
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.add('c-heartrate--red');
      }
    } else {
      if (element) {
        element.classList.remove('c-heartrate--red');
        element.classList.add('c-heartrate--green');
      }
    }
  }

  if (outOfRange.length === 0) {
    gamedone = true;
    for (const [id, value] of Object.entries(hartslag)) {
      const element = document.querySelector(`[data-hartslagID="${id}"]`);
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.remove('c-heartrate--red');
      }
    }
    dataget = false;
    CreatePoints(1, 100, new Date().toISOString());
    SelectGame();
  }
}

const Game1 = () => {
  checkHartslag(120, 130);
  console.log(antwoordSpeler);
  console.log(antwoord);
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    dataget = false;
    antwoordSpeler = "";
    CreatePoints(2, 250, new Date().toISOString());
    SelectGame();
  }
}

const Game2 = () => {
  const outOfRange = [];

  for (const [id, value] of Object.entries(hartslag)) {
    const element = document.querySelector(`[data-hartslagID="${id}"]`);
    if (value < 95 || value > 105) {
      outOfRange.push({ id, value });
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.add('c-heartrate--red');
      }
    } else {
      if (element) {
        element.classList.remove('c-heartrate--red');
        element.classList.add('c-heartrate--green');
      }
    }
  }

  if (outOfRange.length === 0) {
    gamedone = true;
    for (const [id, value] of Object.entries(hartslag)) {
      const element = document.querySelector(`[data-hartslagID="${id}"]`);
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.remove('c-heartrate--red');
      }
    }
    dataget = false;
    CreatePoints(3, 100, new Date().toISOString());
    SelectGame();
  }
}

async function fetchMaze() {
  try {
    const url = `http://${lanIP}/api/v1/maze`;
    const response = await fetch(url);
    console.log(response);
    const data = await response.json();
    mazeData = data.maze;
    antwoord = data.correct_path_code.join('');
    console.log(antwoord);
    currentSeed = data.seed; // Save the seed for later validation
    renderMaze(mazeData);
  } catch (error) {
    console.error("Error fetching maze:", error);
    responseElement.textContent = "Failed to load maze. Please try again.";
    responseElement.style.color = "red";
  }
}

function renderMaze(maze) {
  const mazeRows = maze.split("\n");
  const mazeElement = document.getElementById("maze");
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

const Game3 = () => {
  checkHartslag(120, 130);
  console.log(antwoordSpeler);
  console.log(antwoord);
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    antwoordSpeler = "";
    dataget = false;
    CreatePoints(4, 100, new Date().toISOString());
    SelectGame();
  }
}

async function MemoryGame() {
  const url = `http://${lanIP}/api/v1/get_number/${difficulty}`;
  const response = await fetch(url);
  const data = await response.json();
  fases = data.number;
  console.log(fases);
  dataget = true;
  setTimeout(() => {
    const infomemory = document.querySelector(`[data-game="${game}"]`);
    if (infomemory) {
      infomemory.classList.remove('fadeInFlex');
      infomemory.classList.add('fadeOutFlex');
      setTimeout(() => {
        infomemory.classList.add('u-game__hidden');
      }, 1000); // Match the duration of the fadeOutFlex animation
    }
    console.log(fases);
    showNumber();
  }, 5000);

}

const Game4 = () => {
  checkHartslag(110, 120);
  if (fases[fase] == antwoordSpeler) {
    fase += 1;
    ShowPoints(25);
    roundpoints += 25;
    console.log("Correct");
    if (fase < 5) {
      antwoordSpeler = "";
      show = true;
      SelectGame();
    }
    else {
      handleData
      console.log("Game done");
      gamedone = true;
      dataget = false;
      const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 5, score: roundpoints });
      handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
    }
  }
  else if (antwoordSpeler !== "" && fases[fase] !== antwoordSpeler) {
    wrong = true;
    const error = document.querySelector(".js-fail__memory");
    const errortime = document.querySelector(".js-fail__memory--time");
    error.classList.remove('u-game__hidden', 'fadeOutFlex');
    error.classList.add('fadeInFlex');
    for (let i = 0; i < 6; i++) {
      let time = 5 - i;
      console.log(time);
      setTimeout(() => {
        errortime.innerHTML = time;
      }, i * 1000);
    }
    setTimeout(() => {
      fase += 1;
      console.log(antwoordSpeler)
      console.log("Wrong");
      show = true;
      antwoordSpeler = "";
      wrong = false;
      error.classList.remove('fadeInFlex');
      error.classList.add('u-game__hidden', 'fadeOutFlex');
      if (fase < 5) {
        SelectGame();
      }
      else {
        console.log("Game done");
        gamedone = true;
        dataget = false;
        const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 5, score: roundpoints });
        handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
        SelectGame();
      }
    }, 6000);
  }
}

let timeleft = 0;
let currentPlayertime;
const Game5 = () => {
  const currentPlayer = document.querySelector('input[name="player"]:checked');
  const timerbpm = document.querySelector(".js-timer__bpm");
  if (currentPlayer) {
    const currentPlayerID = parseInt(currentPlayer.value, 10);
    if (hartslag[currentPlayerID] < 80) {
      timeleft = null;
      timerbpm.innerHTML = `00:30`;
    }
    else if (currentPlayerID !== currentPlayertime) {
      timeleft = null;
      timerbpm.innerHTML = `00:30`;
      currentPlayertime = currentPlayerID;
    }
    else {
      console.log(hartslag[currentPlayerID]);

      if (!timeleft) {
        currentPlayertime = currentPlayerID;
        timeleft = 31;
        const countdown = setInterval(() => {
          if (timeleft > 0) {
            timeleft -= 1;
            timerbpm.innerHTML = `00:${timeleft}`;
            console.log(timeleft);
          } else {
            clearInterval(countdown);
            timeleft = null;
            gamedone = true;
            dataget = false;
            CreatePoints(6, 110, new Date().toISOString());
            SelectGame();
          }
        }, 1000);
      }
    }
  }
}

const Game6 = () => {
  if (antwoordSpeler != "") {
    const dict = {};
    antwoordSpeler.split(", ").forEach(item => {
      const [key, value] = item.split(":");
      dict[key] = parseInt(value, 10);
    });
    console.log(dict);
    const differences = {};

    // Check for keys in `antwoord` that are not in `dict` or have different values
    for (const key in antwoord) {
      if (!(key in dict)) {
        differences[key] = [antwoord[key], null];
      } else if (antwoord[key] !== dict[key]) {
        differences[key] = [antwoord[key], dict[key]];
      }
    }

    // Check for keys in `dict` that are not in `antwoord`
    for (const key in dict) {
      if (!(key in antwoord)) {
        differences[key] = [null, dict[key]];
      }
    }

    if (Object.keys(differences).length > 0) {
      console.log("Differences found:");
      for (const key in differences) {
        const value = document.querySelector(`[data-color="${key}"]`);
        if (value) {
          value.style.backgroundColor = 'rgba(255, 0, 0, 0.5)';
        }
      }
      antwoordSpeler = "";
    }
    else {
      console.log("Game 7 done");
      gamedone = true;
      antwoordSpeler = "";
      dataget = false;
      CreatePoints(7, 150, new Date().toISOString());
      SelectGame();
    }
  }
  const notGoodbpms = [];
  Object.keys(hartslag).forEach((key) => {
    if (hartslag[key] < 110) {
      notGoodbpms.push(hartslag[key]);
    }
  });
  console.log(notGoodbpms);
  if (notGoodbpms.length > 0) {
    const inputFields = document.querySelectorAll('.js-antwoord');
    inputFields.forEach(function (inputField) {
      inputField.setAttribute('readonly', true);
    });
  }
  else {
    const inputFields = document.querySelectorAll('.js-antwoord');
    inputFields.forEach(function (inputField) {
      inputField.removeAttribute('readonly');
    }
    );
  }
}
let countdownActive = false;

const Game7 = () => {
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    antwoordSpeler = "";
    dataget = false;
    countdownActive = false;
    const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 8, score: roundpoints });
    handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
    SelectGame();
  }
  else {
    let count = 0;
    const lengthdic = Math.round(Object.keys(hartslag).length / 2);
    for (let key in hartslag) {
      if (hartslag[key] < 120) {
        count++;
      }
    }
    if (count >= lengthdic) {
      if (!countdownActive) {
        startCountdown(10);
      }
    }
    else {
      countdownActive = false
    }
  }
}
const Game8 = () => {
  const gem = document.querySelector(".js-hartslag__gem");
  const values = Object.values(hartslag);
  const sum = values.reduce((acc, rate) => acc + rate, 0);
  const average = Math.round(sum / values.length);
  gem.innerHTML = average;
  if (average >= 130 && !countdownActive) {
    console.log("Start countdown 5 seconds");
    startCountdown(5);
  }
  else if (average < 130 && countdownActive) {
    console.log("Stop countdown");
    countdownActive = false;
    document.querySelector(".js-loadbar").value = 0;
    document.querySelector(".js-loadbar").innerHTML = 0;
    document.querySelector(".js-loadbar--procent").innerHTML = `0`;
  }
}
const startCountdown = (seconds) => {
  countdownActive = true;
  let counter = seconds;
  let timeprocent = 0;
  const interval = setInterval(() => {
    if (countdownActive == true) {
      counter--;
      if (game == 9) {
        timeprocent += 20;
        document.querySelector(".js-loadbar").value = timeprocent;
        document.querySelector(".js-loadbar").innerHTML = timeprocent;
        document.querySelector(".js-loadbar--procent").innerHTML = `${timeprocent}`;
        if (counter < 0) {
          clearInterval(interval);
          countdownActive = false;
          gamedone = true;
          dataget = false;
          CreatePoints(9, 100, new Date().toISOString());
          SelectGame();
        }
      }
      if (game == 8) {
        let points = 0; // Initialize points to 0
        points += -10;  // Subtract 10 from points
        if (counter < 0) {
          ShowPoints(-10)
          roundpoints -= 10;
          console.log(roundpoints);
          clearInterval(interval);
          countdownActive = false;
        }
      }
    }
    else {
      clearInterval(interval);
    }
  }, 1000);
}

const Game9 = () => {
  const outOfRange = [];

  for (const [id, value] of Object.entries(hartslag)) {
    const element = document.querySelector(`[data-hartslagID="${id}"]`);
    if (value > 90) {
      outOfRange.push({ id, value });
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.add('c-heartrate--red');
      }
    } else {
      if (element) {
        element.classList.remove('c-heartrate--red');
        element.classList.add('c-heartrate--green');
      }
    }
  }

  if (outOfRange.length === 0) {
    gamedone = true;
    for (const [id, value] of Object.entries(hartslag)) {
      const element = document.querySelector(`[data-hartslagID="${id}"]`);
      if (element) {
        element.classList.remove('c-heartrate--green');
        element.classList.remove('c-heartrate--red');
      }
    }
    CreatePoints(10, 100, new Date().toISOString());
    GameEnd();
  }
}

function checkHartslag(min, max) {
  let values = Object.values(hartslag);
  let avgBPM = values.reduce((a, b) => a + b) / values.length;
  let newOpacity;
  let newBlur;

  if (avgBPM <= min) {
    newOpacity = 0;
    newBlur = 3;
  } else if (avgBPM >= max) {
    newOpacity = 1;
    newBlur = 0;
  } else {
    newOpacity = (avgBPM - min) / 20; // Linear interpolation between 120 and 140
    newBlur = 3 - (avgBPM - min) / (max - min) * 3; // Linear interpolation between 3 and 0
  }

  document.querySelector(".c-morsecode__game").style.opacity = newOpacity.toString();
  document.querySelectorAll('#maze div div p').forEach(element => {
    element.style.opacity = newOpacity.toString();
  });
  document.querySelector('.js-number').style.filter = `blur(${newBlur}px)`;
}

const GameEnd = () => {
  handleData(`http://${lanIP}/api/v1/session/${SessionId}`, HandleDataPlace, (error) => {}, "PUT", JSON.stringify({ fase: "einde" }));
  window.location.href = `scorebord.html?SessionId=${SessionId}`;
}

const ListenToButton = () => {
  document.querySelectorAll('.js-antwoord').forEach(input => {
    input.addEventListener('input', function () {
      this.style.backgroundColor = '';
    });
  });

  const nextbutton = document.querySelector(".js-next");
  nextbutton.addEventListener("click", function () {
    dataget = true;
    const currentGameElement = document.querySelector(`[data-game="${game}"]`);

    if (currentGameElement) {
      currentGameElement.classList.remove('fadeInFlex');
      currentGameElement.classList.add('fadeOutFlex');
      setTimeout(() => {
        currentGameElement.classList.add('u-game__hidden');
      }, 1000); // Match the duration of the fadeOutFlex animation
    }

    const nextGameElement = document.querySelector(`[data-game="${game}b"]`);
    if (nextGameElement) {
      nextGameElement.classList.remove('u-game__hidden', 'fadeOutFlex');
      nextGameElement.classList.add('fadeInFlex');
    }
  });

  const antwoordButton = document.querySelectorAll(".js-antwoord__button");
  for (const button of antwoordButton) {
    button.addEventListener("click", function () {
      console.log("clicked");
      const allElements = document.querySelectorAll('.js-antwoord');
      const visibleElements = Array.from(allElements).filter(el => el.offsetParent !== null);
      console.log(visibleElements.length);
      antwoordSpeler = "";
      for (const element of visibleElements) {
        if (visibleElements.length > 1) {
          console.log(element.dataset.color);
          antwoordSpeler += `${element.dataset.color}:${element.value}`;
          if (element !== visibleElements[visibleElements.length - 1]) {
            antwoordSpeler += ", ";
          }
        }
        else {
          antwoordSpeler = element.value;
        }
      }
      console.log(antwoordSpeler);
      SelectGame();
    });
  }
}

const GetScores = () => {
  const url = `http://${lanIP}/api/v1/scoreboard`;
  handleData(url, ShowScores, (error) => {
    console.error("Error fetching scores:", error);
  });
}

const ShowScores = (data) => {
  console.log(data);
  const scoreboard = document.querySelector(".js-scoreboard");
  let scoreresults = "";
  for (const score of data) {
    scoreresults += `<tr class="table__row" data-score="${score.sessionID}"><td class="table__cell">${score.groepName}</td><td class="table__cell">${score.sessionDurationInMinSec}</td><td class="table__cell">${score.score}</td></tr>`
  }
  scoreboard.innerHTML = scoreresults;
  const currentGame = document.querySelector(`[data-score="${SessionId}"]`);
  console.log(currentGame);
  currentGame.classList.add('table__row--checked');
}
const init = () => {
  console.log("JavaScript loaded");
  if (document.querySelector(".js-start")) {
    ListenTo();
  }
  if (document.querySelector(".js-instellingen")) {
    socketio.emit("B2F_Scanning_start");
    GetSession();
    BluetoothDevices();
    ListenToStart();
  }
  if (document.querySelector(".js-games")) {
    GetSession();
    GetDevicesGame();
    StartTimer();
    ListenToButton();
    addHint();
    document.querySelector('.js-nextgame').addEventListener('click', () => {
      gamedone = true;
      dataget = false;
      SelectGame();
    });
  }
  if (document.querySelector(".js-scorebord")) {
    GetSession();
    GetScores();
  }
};

document.addEventListener("DOMContentLoaded", init);
