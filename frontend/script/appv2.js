const websiteurl = `${window.location.hostname}`;
const SessionId = new URLSearchParams(window.location.search).get("SessionId");
const lanIP = `${window.location.hostname}:5000`;
const socketio = io(lanIP);
const urlParams = new URLSearchParams(window.location.search);
const gameID = urlParams.get("SessionId");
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
let roundpoints = 0;
let wrong = false;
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
  const url = `http://${lanIP}/api/v1/session/${SessionId}`;
  handleData(url, ShowSession, (error) => {
    console.error("Error fetching session:", error);
  });
};

const ShowSession = (data) => {
  const GroepsnaamElement = document.querySelector(".js-groepsnaam");
  const Groepsnaam = data.groepName;
  difficulty = data.moeilijkheid;
  GroepsnaamElement.innerHTML = Groepsnaam;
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
          moeilijkheid: selectedRadio.value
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
            sessionID: gameID,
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
          window.location.href = `game.html?SessionId=${gameID}`;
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
        const hint = gameHints[gameID];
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
  const url = `http://${lanIP}/api/v1/devicesgame/${gameID}`;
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

const SelectGame = () => {
  if (gamedone == true) {
      let currentGameElement;
    if(game == 4 || game == 5){
      currentGameElement = document.querySelector(`[data-game="${game}b"]`);
    }
    else{
      currentGameElement = document.querySelector(`[data-game="${game}"]`);
    }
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
      Game0();
      break;
    case 2:
      if (dataget == false) {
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
      Game2();
      break;
    case 4:
      if (dataget == false) {
        fetchMaze();
      }
      else{
        Game3();
      }
      break;
    case 5:
      if(dataget == false){
        MemoryGame();   
      }
      else{
        if(show == true){
          showNumber();
        }
        else{
          if(wrong == false){
            Game4();
          }
        } 
      }
      
      break;
    case 6:
      if(dataget == false){
        showDevicesChoose();
      }
      else{
        Game5();
      }
      break;
    case 7:
      Game6();
      break;
    case 8:
      Game7();
      break;
    case 9:
      Game8();
      break;
    case 10:
      Game9();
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
    SelectGame();
  }
}

const Game1 = () => {
  checkHartslag();
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    dataget = false;
    antwoordSpeler = "";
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
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    console.log("Maze done");
    antwoordSpeler = "";
    dataget = false;
    SelectGame();
  }
}

async function MemoryGame(){
  const url = `http://${lanIP}/api/v1/get_number/${difficulty}`;
  const response = await fetch(url);
  const data = await response.json();
  fases = data.number;
  console.log(fases);
  dataget = true;
  setTimeout(()=>{  const infomemory = document.querySelector(`[data-game="${game}"]`);  
  if (infomemory) {
    infomemory.classList.remove('fadeInFlex');
    infomemory.classList.add('fadeOutFlex');
    setTimeout(() => {
      infomemory.classList.add('u-game__hidden');
    }, 1000); // Match the duration of the fadeOutFlex animation
  }
console.log(fases);
showNumber();},5000);

}

const Game4 = () => {
  console.log("Game4");
  console.log(fase);
if(fases[fase] == antwoordSpeler){
  fase += 1;
  if(fase < 5){
    antwoordSpeler = "";
    show = true;
    roundpoints += 10;
    SelectGame();
  }
  else{
    console.log("Game done");
    gamedone = true;
    dataget = false;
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
  if(fase < 5){
    SelectGame();
  }
  else{
    console.log("Game done");
    gamedone = true;
    dataget = false;
    SelectGame();
  }
  }, 6000);
}
}

const showDevicesChoose = () => {
  for(const device of Object.keys(hartslag)){
    console.log(device);
  }
}

const Game5 = () => {
}

const Game6 = () => {
}

const Game7 = () => {
}

const Game8 = () => {
}

const Game9 = () => {
}

function checkHartslag() {
  let values = Object.values(hartslag);
  let avgBPM = values.reduce((a, b) => a + b) / values.length;

  let newOpacity;
  if (avgBPM <= 110) {
    newOpacity = 0;
  } else if (avgBPM >= 130) {
    newOpacity = 1;
  } else {
    newOpacity = (avgBPM - 110) / 20; // Linear interpolation between 120 and 140
  }

  document.querySelector(".c-morsecode__game").style.opacity = newOpacity.toString();
}



const ListenToButton = () => {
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
      for (const element of visibleElements) {
        console.log(element.value);
        antwoordSpeler = element.value;
      }
      SelectGame();
    });
  }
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
};

document.addEventListener("DOMContentLoaded", init);
