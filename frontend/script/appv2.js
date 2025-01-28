const websiteurl = `${window.location.hostname}`;
const SessionId = new URLSearchParams(window.location.search).get("SessionId");

const lanIP = `${window.location.hostname}:5000`;
const socketio = io(lanIP);
const urlParams = new URLSearchParams(window.location.search);
const popupOverlay = document.querySelector(".js-popup-overlay");
const popup = document.querySelector(".js-popup");
const backButton = document.querySelector(".js-back-button");
const confirmButton = document.querySelector(".js-confirm-button");
const hintButton = document.querySelector(".js-hint-button");
const gethint = document.querySelector(".js-get__hint");
let countdownActive;
const gameHints = {
  2: "De sleutel zit verstopt.",
  4: "Het juiste pad leidt tot de juiste code.",
  7: "Zoek de afbeelding die de kamer vult met kleur, tel de balonnen die je ziet.",
  8: "Wat verborgen is aan de achterkant, komt pas tot leven als je het in elkaar zet.",
};
let gamegoing = false;
let hartslag = {}
let gamedone = false;
let game = 1;
let gameprogress = 1;
let games = [2, 3, 4, 5, 6, 7, 8, 9,];
let antwoord = "";
let antwoordSpeler = "";
let dataget = false;
let Startgametime = "";
let punten = 0;
let difficulty = 0;
let show = false;
let wrong = false;
let fases = [];
let fase = 0;
let isSelectingGame = false;
let currentPlayertime;
let AmountOldTips = 0;
const replay = urlParams.has("Restart") ? urlParams.get("Restart") === "True" : false;
const AmountOldTipsLook = (data) => {
  AmountOldTips = data.amount
};
let replaysave = {1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0, 8:0, 9:0, 10:0};
let replaytips = {}
const game1moeilijkheid = [100, 110, 120]
const game2moeilijkheid = [110, 120, 130]
const game3moeilijkheid = [95, 105, 115]
const game4moeilijkheid = [120, 130, 140]
const game5moeilijkheid = [120, 130, 140]
const game6moeilijkheid = [110, 120, 130]
const game7moeilijkheid = [100, 110, 120]
const game8moeilijkheid = [100, 110, 120]
const game9moeilijkheid = [120, 130, 140]
const game10moeilijkheid = [105, 95, 90]

const Instellingen = (data) => {
  window.location.href = `instellingen.html?SessionId=${data.SessionId}`;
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
  if (document.querySelector('.js-scorebord')) {
    console.log("Scoreboard");
    const url = `http://${lanIP}/api/v1/scoreboard/${difficulty}/${SessionId}`;
    handleData(url, ShowScores, (error) => {
      const scoreboard = document.querySelector(".js-scoreboard");
      scoreboard.innerHTML = "";
    });
  }

  if (document.querySelector('.js-games')) {
    SetDifficulty();
    GroepsnaamElement.innerHTML = Groepsnaam;
    const payload = JSON.stringify({ fase: 'start' });
    handleData(`http://${lanIP}/api/v1/session/${SessionId}`, GetDevicesGame, (error) => { }, "PUT", payload, null);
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
        devices += `<label class="c-player__option js-device" for="${device.deviceID}" data-deviceID="${device.deviceID}"><input id="${device.deviceID}" type="checkbox" name="scientist" value="${device.name}"><img class="c-scientist__${device.name.toLowerCase()}" src="${device.img}" alt="${device.name} Scientist"></label>`;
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

      if(devicesContainer != "") {
        document.querySelector(".js-verbindt").classList.add("u-game__hidden");
      }
      else{
        document.querySelector(".js-verbindt").classList.remove("u-game__hidden");
      }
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

const CreateUser = (data, sessiondata) => {
  const created = false;
  for (const session of data.Sessions) {
    if (session.groepName == sessiondata.groepsnaam) {
      document.querySelector(".js-error").innerHTML = "Groepsnaam bestaat al";
      created = true;
    }
  }
  if (created == false) {
    console.log(sessiondata);
    const creategame = JSON.stringify({
      groepsnaam: sessiondata.groepsnaam,
      moeilijkheidsgraad: sessiondata.moeilijkheidsgraad
    });
    const url = `http://${lanIP}/api/v1/session`;
    handleData(url, CreateUserDevices, (error) => {
      console.error("Error during device creation:", error);
    }, "POST", creategame, sessiondata.devices);
  }
}

const CreateUserDevices = (session, devices) => {
  let ConnectDevices = [];
  for (const device of devices) {
    const creategamedevice = JSON.stringify({
      sessionID: session.SessionId,
      deviceID: device.id
    });
    const devicesession = `http://${lanIP}/api/v1/devices`;
    console.log(creategamedevice);
    handleData(devicesession, null, (error) => { console.error("Something went wrong", error); }, "POST", creategamedevice);
    ConnectDevices.push(parseInt(device.id));
  }
  socketio.emit("BF2_Playing_Devices", { ConnectDevices: ConnectDevices });
  const loading = document.querySelector(".js-loading--devices");
  loading.classList.remove("hidden");
  socketio.on("BF2_Devices_Connected", (data) => {
    window.location.href = `game.html?SessionId=${session.SessionId}`;
  });
}

const ListenToStart = () => {
  const startgame = document.querySelector(".js-start__game");
  startgame.addEventListener("click", async function () {
    const groepsnaam = document.querySelector(".js-antwoord").value;
    const moeilijkheid = document.querySelector('input[name="difficulty"]:checked');
    const devices = document.querySelectorAll("input[name='scientist']:checked");
    let errors = "";

    if (groepsnaam && moeilijkheid && devices.length >= 2) {
      document.querySelector(".js-error").innerHTML = "";
      socketio.emit("B2F_Scanning_Stop");

      const urlsession = `http://${lanIP}/api/v1/session`;

      const startsession = { moeilijkheidsgraad: moeilijkheid.value, groepsnaam: groepsnaam, devices: devices };

      try {
        const url = `http://${lanIP}/api/v1/session`;
        handleData(url, CreateUser, null, "GET", null, startsession);
      } catch (error) {
        console.error("Error during session creation:", error);
      }
    } else {
      if (!groepsnaam || !moeilijkheid || devices.length < 2) {
       document.querySelector(".js-error").innerHTML = "Selecteer en vul alle velden in<br>";
    }
    }
  });
};

const HandleDataPlace = (data) => { };

const ListenToHeart = (devices) => {
  let spelerdevices = "";
  let choosespelers = "";
  for (const device of devices.Devices) {
    spelerdevices += `
        <div class="c-footer__player">
            <div class="c-footer__player__content">
                <svg width="175" height="153" viewBox="0 0 149 130" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path class="c-stroke--${device.name.toLowerCase()}"
                        d="M74.5 128C74.5 128 2 87.9091 2 40.6591C2 30.4061 5.96608 20.573 13.0257 13.323C20.0854 6.073 29.6604 2 39.6442 2C55.3921 2 68.8812 10.8128 74.5 24.9091C80.1187 10.8128 93.6079 2 109.356 2C119.34 2 128.915 6.073 135.974 13.323C143.034 20.573 147 30.4061 147 40.6591C147 87.9091 74.5 128 74.5 128Z"
                        fill="white" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
                <div class="c-footer__player__content__text">
                    <h2 data-hartslagID="${device.deviceID}"  data-hartslag="${device.deviceID}" class="c-bpm_text">0</h2>
                    <p data-hartslagID="${device.deviceID}" class="">BPM</p>
                </div>
            </div>
        </div>
        `;
    choosespelers += `<label class="c-player__option">
                    <input type="radio" name="scientist" value="${device.deviceID}">
                    <img class="c-img--small c-scientist__${device.name.toLowerCase()}" src="images/Scientist_${device.name.toLowerCase()}.png" alt="${device.name} Scientist">
                    </label>`;
    hartslag[device.deviceID] = 0;
  }
  const choosespeler = document.querySelector(".js-radio__player");
  choosespeler.innerHTML = choosespelers;
  const speler = document.querySelector(".c-footer");
  speler.innerHTML = spelerdevices;

  socketio.on("BF2_HeartRate", (data) => {
    const bpm = document.querySelector(`[data-hartslag="${data.Device}"]`);
    hartslag[data.Device] = data.Heart_rate;
    bpm.innerHTML = `${data.Heart_rate}`;
    if (!isSelectingGame) {
      SelectGame();
    }
  });

  document.querySelector(".js-stop").addEventListener("click", function () {
    socketio.emit("BF2_Connect_Stop");
  });

};

const GetDevicesGame = (data) => {
  StartTimer();
  const url = `http://${lanIP}/api/v1/devicesgame/${SessionId}`;
  handleData(url, ListenToHeart, (error) => {
    console.error("Error fetching devices:", error), "GET", null, null;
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
  console.log("Morse code is fetched");
  dataget = true;
}

const SelectGame = () => {
  if (gamedone == true) {
    antwoordSpeler = "";
    const showHint = document.querySelector(".js-hint--show");
    const hintElement = document.querySelector(".js-hint");
    const getHint = document.querySelector(".js-get__hint");
    
    isSelectingGame = true;
    let currentGameElement;
    if (game == 4 || game == 5) {
      currentGameElement = document.querySelector(`[data-game="${game}b"]`);
    } else {
      currentGameElement = document.querySelector(`[data-game="${game}"]`);
    }
    if (currentGameElement) {
      hintElement.classList.add('fadeOutFlex')
      hintElement.classList.remove("c-popup__items");
      
      if(game == 6 || game == 2){
        currentGameElement.classList.add('fadeOutFlex6');
      }
      else{
        currentGameElement.classList.add('fadeOutFlex');
      }
      currentGameElement.classList.remove('c-main');
      setTimeout(() => {
        hintElement.classList.add('u-game__hidden');
        if(game == 6 || game == 2){
          currentGameElement.classList.remove('fadeOutFlex6');
        }
        else{
        hintElement.classList.remove('fadeOutFlex');
        }
        getHint.classList.remove('u-game__hidden');
        getHint.classList.add('c-popup__items');
        currentGameElement.classList.add('u-game__hidden');
        currentGameElement.classList.remove('fadeOutFlex');
        if(games.length >0){
        let randomIndex = Math.floor(Math.random() * games.length);
        let randomGame = games[randomIndex];
        games.splice(randomIndex, 1);
        game = randomGame;
        }
        else{
          game = 10;
        }
        gameprogress += 1;
        if (game in gameHints) {
          console.log("Show hint");
          showHint.classList.remove("u-game__hidden");
        }
        else {
          showHint.classList.add("u-game__hidden");
        }
        const nextGameElement = document.querySelector(`[data-game="${game}"]`);
        if (nextGameElement) {
          nextGameElement.classList.remove('u-game__hidden', 'fadeOutFlex');
          nextGameElement.classList.add('c-main');
          const progressBar = document.querySelector(`.c-progressbar__bar[data-GameDone="${gameprogress}"]`);
          if (progressBar) {
            progressBar.classList.add('c-progressbar__bar--checked');
          }
          dataget = false;
          gamedone = false;
          isSelectingGame = false; // Reset the flag
          SelectGame();
        }
      }, 1000); // Match the duration of the fadeOutFlex animation
    }
  }
  switch (game) {
    case 1:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      } else {
        Game0();
      }
      break;
    case 2:
      if (dataget == false) {
        const url = `http://${lanIP}/api/v1/morse`;
        handleData(url, MorseCode, (error) => {
          console.error("Error fetching morse:", error), 'GET';
        });
        Startgametime = new Date().toISOString();
      }
      if (dataget == true) {
        Game1();
      }
      break;
    case 3:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      } else {
        Game2();
      }
      break;
    case 4:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        fetchMaze();
      } else {
        Game3();
      }
      break;
    case 5:
      if (dataget == false) {
        MemoryGame();
        roundpoints = 0;
      } else {
        if (show == true) {
          console.log("show number");
          checkHartslag(game5moeilijkheid[difficulty - 1], game5moeilijkheid[difficulty - 1] + 10);
          showNumber();
        } else {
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
      } else {
        Game5();
      }
      break;
    case 7:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        antwoord = { R: 22, B: 13, G: 8, Y: 11 };
        antwoordSpeler = "";
        dataget = true;
      } else {
        console.log(antwoord)
        Game6();
      }
      break;
    case 8:
      if (dataget == false) {
        roundpoints = 0;
        antwoord = "A419J98Y525";
        dataget = true;
      } else {
        Game7();
      }
      break;
    case 9:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      } else {
        Game8();
      }
      break;
    case 10:
      if (dataget == false) {
        Startgametime = new Date().toISOString();
        dataget = true;
      } else {
        Game9();
      }
      break;
  }
}

const Game0 = () => {
  const outOfRange = [];
  console.log(hartslag);
  for (const [id, value] of Object.entries(hartslag)) {
    const elements = document.querySelectorAll(`[data-hartslagid="${id}"]`);
    if (value < game1moeilijkheid[difficulty - 1]) {
      outOfRange.push({ id, value });
      elements.forEach(element => {
        element.classList.add('c-heartrate--rood');
      });
    } else {
      elements.forEach(element => {
        element.classList.remove('c-heartrate--rood');
      });
    }
  }

  if (outOfRange.length === 0) {

    for (const [id, value] of Object.entries(hartslag)) {
      const element = document.querySelector(`[data-hartslagID="${id}"]`);
      if (element) {
        element.classList.remove('c-heartrate--rood');
      }
    }
    dataget = false;
    CreatePoints(1, 100, new Date().toISOString());
    gamedone = true;
    SelectGame();
  }
}

const Game1 = () => {
  checkHartslag(game2moeilijkheid[difficulty - 1], game2moeilijkheid[difficulty - 1] + 10);
  if (antwoordSpeler == antwoord) {
    console.log("Game 2 done");
    dataget = false;
    antwoordSpeler = "";
    CreatePoints(2, 250, new Date().toISOString());
    gamedone = true;
    SelectGame();
  }
  else if (antwoordSpeler !== "" && antwoordSpeler !== antwoord) {
    document.querySelector(".js-error--morsecode").innerHTML = "Fout antwoord";
  }
}
const Game2 = () => {
  const outOfRange = [];
  for (const [id, value] of Object.entries(hartslag)) {
    const elements = document.querySelectorAll(`[data-hartslagID="${id}"]`);
    if (value < game3moeilijkheid[difficulty - 1] - 10 || value > game3moeilijkheid[difficulty - 1]+10) {
      outOfRange.push({ id, value });
      elements.forEach(element => {
        if (element) {
          element.classList.add('c-heartrate--rood');
        }
      });
    } else {
      elements.forEach(element => {
        if (element) {
          element.classList.remove('c-heartrate--rood');
        }
      });
    }
  }

  if (outOfRange.length === 0) {

    for (const [id, value] of Object.entries(hartslag)) {
      const elements = document.querySelectorAll(`[data-hartslagID="${id}"]`);
      elements.forEach(element => {
        if (element) {
          element.classList.remove('c-heartrate--rood');
        }
      });
    }
    console.log("Game 3 done");
    CreatePoints(3, 100, new Date().toISOString());
    gamedone = true;
    dataget = false;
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
  checkHartslag(game4moeilijkheid[difficulty - 1], game4moeilijkheid[difficulty - 1] + 10);
  if (antwoordSpeler == antwoord) {
    antwoordSpeler = "";
    gamedone = true;
    CreatePoints(4, 100, new Date().toISOString());
    SelectGame();
  }
  else if (antwoordSpeler !== "" && antwoordSpeler !== antwoord) {
    document.querySelector(".js-error--maze").innerHTML = "Fout antwoord";
  }
}

const showNumber = () => {
  const memoryElement = document.querySelector(`[data-game="${game}b"]`);
  const memoryStartElement = document.querySelector(`[data-game="${game}"]`);
  const inputElement = memoryElement.querySelector('input');
  const level = document.querySelector('.js-level');
  inputElement.value = "";
  const numberElement = document.querySelector(`.js-number`);
  if (fase == 0) {
    memoryStartElement.classList.add('fadeOutFlex');
    memoryStartElement.classList.remove('c-main');
    setTimeout(() => {
      memoryStartElement.classList.add('u-game__hidden');
      memoryStartElement.classList.remove('fadeOutFlex');
      numberElement.innerHTML = fases[fase];
      numberElement.classList.remove('u-game__hidden', 'fadeOutFlex');
      numberElement.classList.add('fadeInFlex');
      setTimeout(() => {
        level.innerHTML = `${fase + 1}`;
        numberElement.classList.add('fadeOutFlex')
        numberElement.classList.remove('c-main');
        setTimeout(() => {
          numberElement.classList.add('u-game__hidden');
          numberElement.classList.remove('fadeOutFlex');
          memoryElement.classList.remove('u-game__hidden', 'fadeOutFlex');
          memoryElement.classList.add('c-main');
        }, 1000);
      }, 4000);
    }, 1000);
  }

  else {
    memoryElement.classList.add('fadeOutFlex');
    memoryElement.classList.remove('c-main');
    setTimeout(() => {
      memoryElement.classList.add('u-game__hidden');
      memoryElement.classList.remove('fadeOutFlex');
      numberElement.innerHTML = fases[fase];
      numberElement.classList.remove('u-game__hidden', 'fadeOutFlex');
      numberElement.classList.add('fadeInFlex');
      setTimeout(() => {
        level.innerHTML = `${fase + 1}`;
        numberElement.classList.add('fadeOutFlex')
        numberElement.classList.remove('c-main');
        setTimeout(() => {
          numberElement.classList.add('u-game__hidden');
          numberElement.classList.remove('fadeOutFlex');
          memoryElement.classList.remove('u-game__hidden', 'fadeOutFlex');
          memoryElement.classList.add('c-main');
        }, 1000);
      }, 4000);
    }, 1000);
  }
  show = false;
};

async function MemoryGame() {
  const url = `http://${lanIP}/api/v1/get_number/${difficulty}`;
  const response = await fetch(url);
  const data = await response.json();
  fases = data.number;
  console.log(fases);
  dataget = true;
  setTimeout(() => {
    show = true;
    SelectGame();
  }, 4000);
}

const Game4 = () => {
  if (fases[fase] == antwoordSpeler) {
    fase += 1;
    ShowPoints(25);
    roundpoints += 25;
    if (fase < 5) {
      antwoordSpeler = "";
      show = true;
      SelectGame();
    }
    else {
      dataget = false;
      if(replay == true){
        replaysave[game] = roundpoints;
      }
      if(replay == false){
      const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 5, score: roundpoints});
      handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
      }
      gamedone = true;
      SelectGame();
    }
  }
  else if (antwoordSpeler !== "" && fases[fase] !== antwoordSpeler) {
    wrong = true;
    const failmemory = document.querySelector(".js-fail__memory");
    const errortime = document.querySelector(".js-fail__memory--time");
    failmemory.classList.remove("u-game__hidden");
    failmemory.classList.add("fadeInFlex");
    for (let i = 0; i < 6; i++) {
      let time = 5 - i;
      console.log(time);
      setTimeout(() => {
        errortime.innerHTML = time;
      }, i * 1000);
    }
    setTimeout(() => {
      fase += 1;
      if (fase < 5) {
        show = true;
        antwoordSpeler = "";
        wrong = false;
        failmemory.classList.add("u-game__hidden");
        failmemory.classList.remove("fadeInFlex");
        SelectGame();
      }
      else {
        wrong = false;
        dataget = false;
        if(replay == true){
          replaysave[game] = roundpoints;
        }
        if(replay == false){
          const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 5, score: roundpoints});
          handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
        }
        gamedone = true;
        SelectGame();
      }
    }, 6000);
  }
}

const Game5 = () => {
  console.log("Game 6");
  const currentPlayer = document.querySelector('input[name="scientist"]:checked');
  const timerbpm = document.querySelector(".js-timer__bpm");
  if (currentPlayer) {
    console.log(currentPlayer.value);
    const currentPlayerID = parseInt(currentPlayer.value, 10);
    if (hartslag[currentPlayerID] < game6moeilijkheid[difficulty - 1]) {
      timeleft = null;
      timerbpm.innerHTML = `00:30`;
    }
    else if (currentPlayerID !== currentPlayertime) {
      console.log("Start timer");
      timeleft = null;
      timerbpm.innerHTML = `00:30`;
      currentPlayertime = currentPlayerID;
    }
    else {
      console.log(hartslag[currentPlayerID]);
      if (timeleft === null) {
        currentPlayertime = currentPlayerID;
        timeleft = 31;
        const countdown = setInterval(() => {
          if (timeleft > 0) {
            timeleft -= 1;
            if (timeleft < 10) {
              timerbpm.innerHTML = `00:0${timeleft}`;
            }
            else {
              timerbpm.innerHTML = `00:${timeleft}`;
            }
            console.log(timeleft);
          } else {
            clearInterval(countdown);
            gamedone = true;
            dataget = false;
            timeleft = null;
            CreatePoints(6, 110, new Date().toISOString());
            SelectGame();
          }
        }, 1000);
      }
    }
  }
}

const Game6 = () => {
  const inputFields = document.querySelectorAll('.js-antwoord__lock');
  if (antwoordSpeler != "") {
    console.log(antwoordSpeler);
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
      document.querySelector(".js-error--colorpuzzel").innerHTML = "Fout antwoord";
      antwoordSpeler = "";
    }
    else {
      gamedone = true;
      dataget = false;
      antwoordSpeler = "";
      inputFields.forEach(function (inputField) {
        inputField.removeAttribute('readonly');
      });
      CreatePoints(7, 150, new Date().toISOString());
      SelectGame();
    }
  }
  if (dataget == true) {
    const notGoodbpms = [];
    Object.keys(hartslag).forEach((key) => {
      if (hartslag[key] < game7moeilijkheid[difficulty - 1]) {
        notGoodbpms.push(hartslag[key]);
      }
    });
    console.log(notGoodbpms);
    if (notGoodbpms.length > 0) {
      inputFields.forEach(function (inputField) {
        inputField.setAttribute('readonly', true);
      });
    }
    else {
      inputFields.forEach(function (inputField) {
        inputField.removeAttribute('readonly');
      }
      );
    }
  }
}

const Game7 = () => {
  if (antwoordSpeler == antwoord) {
    gamedone = true;
    antwoordSpeler = "";
    dataget = false;
    countdownActive = false;
    if(replay == true){
      replaysave[game] = roundpoints;
    }
    if(replay == false){
    const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 8, score: roundpoints});
    handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
    }
    SelectGame();
  }
  else if (antwoordSpeler !== "" && antwoordSpeler !== antwoord) {
    document.querySelector(".js-error--puzzel").innerHTML = "Fout antwoord";
    antwoordSpeler = "";
  }
  else {
    let count = 0;
    const lengthdic = Math.round(Object.keys(hartslag).length / 2);
    for (let key in hartslag) {
      if (hartslag[key] < game8moeilijkheid[difficulty - 1]) {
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
  if (average >= game9moeilijkheid[difficulty - 1] && !countdownActive) {
    console.log("Start countdown 5 seconds");
    startCountdown(5);
  }
  else if (average < game9moeilijkheid[difficulty - 1] && countdownActive) {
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
    if (value > game10moeilijkheid[difficulty - 1]) {
      outOfRange.push({ id, value });
      if (element) {
        element.classList.add('c-heartrate--rood');
      }
    } else {
      if (element) {
        element.classList.remove('c-heartrate--rood');
      }
    }
  }

  if (outOfRange.length === 0) {
    gamedone = true;
    for (const [id, value] of Object.entries(hartslag)) {
      const element = document.querySelector(`[data-hartslagID="${id}"]`);
      if (element) {
        element.classList.remove('c-heartrate--rood');
      }
    }
    CreatePoints(10, 100, new Date().toISOString());
    GameEnd();
  }
}

const GameEnd = () => {
  if(replay == true){
    const json = JSON.stringify({ score: replaysave, tipsused : AmountOldTips});
  handleData(`http://${lanIP}/api/v1/replay/${SessionId}`, HandleDataPlace, (error) => { }, "PUT", json);
  }
  handleData(`http://${lanIP}/api/v1/old_tips/${parseInt(SessionId, 10)}/${parseInt(AmountOldTips, 10)}`, HandleDataPlace, (error) => { }, "DELETE");
  handleData(`http://${lanIP}/api/v1/session/${SessionId}`, HandleDataPlace, (error) => { }, "PUT", JSON.stringify({ fase: "einde" }));
  window.location.href = `scorebord.html?SessionId=${SessionId}`;
}

const ShowPoints = (data) => {
  console.log(data);
  if(replay == true){
    replaysave[game] = data.score;
  }
  const points = document.querySelector(".js-points");
  if (data.score !== undefined) {
    punten += data.score;
  } else if (typeof data === 'number') {
    punten += data;
  }
  points.innerHTML = punten;
}
const CreatePoints = (GameID, Maxpunten, Endgametime) => {
  if(replay == false){
  const url = `http://${lanIP}/api/v1/calculate_score_send`;
  const points = JSON.stringify({ starttijd: Startgametime, eindtijd: Endgametime, sessionID: SessionId, gameID: GameID, maxpunten: Maxpunten }); 
  handleData(url, ShowPoints, (error) => {
    console.error("Error making points:", error)
  }, "POST", points);
 }
 if(replay == true){
  const url = `http://${lanIP}/api/v1/calculate_score`;
  const points = JSON.stringify({ starttijd: Startgametime, eindtijd: Endgametime, maxpunten: Maxpunten }); 
  handleData(url, ShowPoints, (error) => {
    console.error("Error making points:", error)
  }, "POST", points);
 }
}

function checkHartslag(min, max) {
  let values = Object.values(hartslag);
  let avgBPM = values.reduce((a, b) => a + b) / values.length;
  let newOpacity;
  let newBlur;

  if (avgBPM <= min) {
    newOpacity = 0;
    newBlur = 5;
  } else if (avgBPM >= max) {
    newOpacity = 1;
    newBlur = 0;
  } else {
    newOpacity = (avgBPM - min) / 20; // Linear interpolation between 120 and 140
    newBlur = 5 - (avgBPM - min) / (max - min) * 5; // Linear interpolation between 3 and 0
  }
  if (game == 2) {
    document.querySelector(".c-morsecode__game").style.opacity = newOpacity.toString();
  }
  if (game == 4) {
    document.querySelectorAll('#maze div div p').forEach(element => {
      element.style.opacity = newOpacity.toString();
    });
  }
  if (game == 5) {
    document.querySelector('.js-number').style.filter = `blur(${newBlur}px)`;
  }
}

const ListenToButton = () => {
  document.querySelectorAll('.js-antwoord').forEach(input => {
    input.addEventListener('input', function () {
      this.style.backgroundColor = '';
    });
  });
  document.querySelectorAll('.js-back').forEach(button => {
    button.addEventListener('click', function () {
      const currentGameElement = document.querySelector(`[data-game="${game}b"]`);
      if (currentGameElement) {
        currentGameElement.classList.remove('c-main');
        currentGameElement.classList.add('fadeOutFlex');
        setTimeout(() => {
          currentGameElement.classList.add('u-game__hidden');
          currentGameElement.classList.remove('fadeOutFlex');
          const nextGameElement = document.querySelector(`[data-game="${game}"]`);
          if (nextGameElement) {
            nextGameElement.classList.remove('u-game__hidden', 'fadeOutFlex');
            nextGameElement.classList.add('c-main');
          }
        }, 1000); // Match the duration of the fadeOutFlex animation
      }
    });
  });
  const nextbutton = document.querySelector(".js-next");
  nextbutton.addEventListener("click", function () {
    dataget = true;
    const currentGameElement = document.querySelector(`[data-game="${game}"]`);

    if (currentGameElement) {
      currentGameElement.classList.remove('c-main');
      currentGameElement.classList.add('fadeOutFlex');
      setTimeout(() => {
        currentGameElement.classList.add('u-game__hidden');
        currentGameElement.classList.remove('fadeOutFlex');
        const nextGameElement = document.querySelector(`[data-game="${game}b"]`);
        if (nextGameElement) {
          nextGameElement.classList.remove('u-game__hidden', 'fadeOutFlex');
          nextGameElement.classList.add('c-main');
        }
      }, 1000); // Match the duration of the fadeOutFlex animation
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
  const hintElement = document.querySelector(".js-popup__hint");
  const hintBackButton = document.querySelector(".js-back-button");
  const hintConfirmButton = document.querySelector(".js-confirm-button");
  const hintGet = document.querySelector(".js-get__hint ");
  const hint = document.querySelector(".js-hint");
  const hintText = document.querySelector(".js-hint__text");
  const hintCloseButton = document.querySelector(".js-close-popup");
  hintBackButton.addEventListener("click", () => {
    hintElement.classList.add('fadeOutFlex--overlay--hint');
    hintElement.classList.remove("c-popup--hint--back");
    setTimeout(() => {
      hintElement.classList.add('u-game__hidden');
      hintElement.classList.remove('fadeOutFlex--overlay--hint');
    }, 1000);
  });

  hintConfirmButton.addEventListener("click", () => {
    hintText.innerHTML = gameHints[game];
    hintGet.classList.add('fadeOutFlexButHint');
    hintGet.classList.remove("c-popup--hint--back");
    setTimeout(() => {
      hintGet.classList.add('u-game__hidden');
      hintGet.classList.remove('fadeOutFlexButHint');
      hint.classList.remove('u-game__hidden');
      hint.classList.add('c-popup__items');
    }, 1000);
    ShowPoints(-100);
    if(replay == true){
      replaytips += 1;
    }
    else{
    const jsondata = JSON.stringify({ sessionID: SessionId, gameID: 11, score: -100});
    handleData(`http://${lanIP}/api/v1/gamescore`, HandleDataPlace, (error) => { }, "POST", jsondata);
  }
  });

  hintCloseButton.addEventListener("click", () => {
    hintElement.classList.add('fadeOutFlex');
    hintElement.classList.remove("c-popup__items");
    setTimeout(() => {
      hintElement.classList.add('u-game__hidden');
      hintElement.classList.remove('fadeOutFlex');
    }, 1000);
  });

  hintButton.addEventListener("click", () => {
    hintElement.classList.add("c-popup--hint--back");
    hintElement.classList.remove("u-game__hidden");
  });
}

const ShowScores = (data) => {
  console.log(data);
  const scoreboard = document.querySelector(".js-scoreboard");
  let scoreresults = "";
  for (const score of data) {
    scoreresults += `<tr class="table__row" data-score="${score.sessionID}"><td class="table__cell">${score.groepName}</td><td class="table__cell">${score.sessionDurationInSeconds}</td><td class="table__cell">${score.score}</td></tr>`
  }
  scoreboard.innerHTML = scoreresults;
  const currentGame = document.querySelector(`[data-score="${SessionId}"]`);
  console.log(currentGame);
  currentGame.classList.add('table__row--checked');
}

const ShowDisconnect = (data) => {
  console.log("Device disconnected");
  const reconenctoverlay = document.querySelector(".js-reconnect");
  const reconenctoverlaytext = document.querySelector(".js-reconnect__text");
  reconenctoverlaytext.innerHTML = data;
  reconenctoverlay.classList.add('c-popup-overlay--connection');
  reconenctoverlay.classList.remove('u-game__hidden');
}

const ShowReconnect = () => {
  const reconenctoverlay = document.querySelector(".js-reconnect");
  reconenctoverlay.classList.add("fadeOutFlex--overlay");
  reconenctoverlay.classList.remove("c-popup-overlay--connection");
  setTimeout(() => {
    reconenctoverlay.classList.add("u-game__hidden");
    reconenctoverlay.classList.remove("fadeOutFlex--overlay");
  }, 1000);
}

const SetDifficulty = () => {
  const difficulties = [
    game1moeilijkheid,
    game2moeilijkheid,
    game3moeilijkheid,
    game4moeilijkheid,
    game5moeilijkheid,
    game6moeilijkheid,
    game7moeilijkheid,
    game8moeilijkheid,
    game9moeilijkheid,
    game10moeilijkheid
  ];

  for (let i = 1; i <= 10; i++) {
    console.log(difficulties[i - 1][difficulty - 1]);
    console.log(difficulties[i - 1][difficulty - 1]);
    const difficultyElement = document.querySelector(`.js-game__difficulty--${i}`);
    difficultyElement.innerHTML = difficulties[i - 1][difficulty - 1];
  }
};

// Functie om de timer weer te geven in het format "00:00:00"
function formatTime(ms) {
  const hours = Math.floor(ms / (1000 * 60 * 60));
  const minutes = Math.floor((ms % (1000 * 60 * 60)) / (1000 * 60));
  const seconds = Math.floor((ms % (1000 * 60)) / 1000);
  return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

// Functie om de timer te updaten
function updateTimer() {
  const endTime = localStorage.getItem('scoreboardResetTime');
  const now = new Date().getTime();

  if (endTime) {
    const remainingTime = endTime - now;

    // Als de tijd om is, reset de timer
    if (remainingTime <= 0) {
      console.log("Resetting scoreboard");
      handleData(`http://${lanIP}/api/v1/reset_scoreboard`, null, (error) => {
        console.error("Error resetting scoreboard:", error);
      }, "DELETE");
      const scoreboard = document.querySelector(".js-scoreboard");
      scoreboard.innerHTML = "";
      localStorage.setItem('scoreboardResetTime', now + 2 * 24 * 60 * 60 * 1000); // Reset de timer naar 2 dagen later
      document.querySelector(".o-button-reset").textContent = "Het scorebord reset binnen: 2 dagen"; // Herstart de timertekst
    } else {
      document.querySelector(".o-button-reset").textContent = `Het scorebord reset binnen: ${formatTime(remainingTime)}`;
    }
  } else {
    // Als er geen tijd is ingesteld, stel deze in naar 2 dagen vanaf nu
    localStorage.setItem('scoreboardResetTime', now + 2 * 24 * 60 * 60 * 1000);
    document.querySelector(".o-button-reset").textContent = "Het scorebord reset binnen: 2 dagen";
  }
}

const ListenToScoreButtons = () => {
  document.querySelector(".js-stop__connection").addEventListener("click", () => {
    socketio.emit("BF2_Connect_Stop");
  });
  document.querySelector(".js-replay").addEventListener("click", () => {
    console.log("Replay");
    window.location.href = `game.html?SessionId=${SessionId}&Restart=True`;
});
}

const init = () => {
  console.log("JavaScript loaded");
  if (document.querySelector(".js-instellingen")) {
    socketio.emit("B2F_Scanning_start");
    BluetoothDevices();
    ListenToStart();
  }
  if (document.querySelector(".js-games")) {
    GetSession();
    document.querySelector('.js-nextgame').addEventListener('click', () => {
      gamedone = true;
      SelectGame();
    });
    ListenToButton();
    socketio.on("B2F_device_disconnected", ShowDisconnect);
    socketio.on("B2F_device_reconnected", ShowReconnect);
    console.log(replay);
    if(replay == true){
      const url = `http://${lanIP}/api/v1/old_tips/${SessionId}`;
      handleData(url, AmountOldTipsLook, (error) => {
        console.error("Error fetching tips:", error)
      });
    }
  }
  if (document.querySelector(".js-scorebord")) {
    GetSession();
    updateTimer();
    setInterval(updateTimer, 1000);
    ListenToScoreButtons();
  }
};

document.addEventListener("DOMContentLoaded", init);
