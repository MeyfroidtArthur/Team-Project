const websiteurl = `${window.location.hostname}`;
const SessionId = new URLSearchParams(window.location.search).get("SessionId");
const lanIP = `${window.location.hostname}:5000`;
const socketio = io(lanIP);
const urlParams = new URLSearchParams(window.location.search);
const gameID = urlParams.get("SessionId");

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
  console.log(Groepsnaam);
  GroepsnaamElement.innerHTML = Groepsnaam;
};

const BluetoothDevices = () => {
  let devicesContainer = document.querySelector(".js-form__player");
  socketio.on("B2F_Found_Devices", (data) => {
    // Collect existing devices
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
      const parsedDevice = JSON.parse(device);
      devicesfound.push(parsedDevice.deviceID);
      if (!existingdevcies.includes(parsedDevice.deviceID)) {
        devices += `<label class="js-device c-form__player--container" for="${parsedDevice.deviceID}" data-deviceID="${parsedDevice.deviceID}">
                      <input class="c-form__player--checkbox" id="${parsedDevice.deviceID}" type="checkbox" name="players" value="${parsedDevice.name}">
                      <p class="c-form__player--circle">${parsedDevice.name}</p>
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
      console.log(`Selected difficulty: ${selectedRadio.value}`);
      console.log(players);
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
          lol,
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
            lol,
            (error) => {
              console.error("Error creating game device:", error);
            },
            "POST",
            creategamedevice
          );


        }
      }
    } else {
      alert("Selecteer minstens 2 spelers");
    }
  });
};
const lol = (data) => {
  console.log(data);
};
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
};

document.addEventListener("DOMContentLoaded", init);
