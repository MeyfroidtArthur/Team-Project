const lanIP = `${window.location.hostname}:5000`;
const socketio = io(lanIP);
let players = []
socketio.on('B2F_connected', (arg) => {
    console.log(
      `Backend is connected`
    );
});
socketio.on('B2F_heart_rate', (arg) => {
  console.log(
    arg
  );
  const heartrate = document.querySelector('.harslag-js');
  console.log(heartrate.innerHTML);
  heartrate.innerHTML = arg.data;
});
socketio.on('B2F_Found_Devices', (arg) => {
  console.log(arg.Devices);
  const bollen = document.querySelector('.js-bollen');
  console.log(bollen)
  let newDevice = ''; 
  
  for (const key in arg.Devices) {
    console.log(arg.Devices[key]);
    newDevice += `<div class="bol js-bol" data-device="${arg.Devices[key]}"> <h2>Player <span>${arg.Devices[key]}</span></h2> </div>`;
  }
  
  bollen.innerHTML = newDevice;
  AddBol();
});

const AddBol = function() {
  const bollen = document.querySelectorAll('.js-bol');
  bollen.forEach(function(bol) {
    bol.addEventListener('click', function() {
      const device = bol.getAttribute('data-device')
      if (bol.classList.contains('active')) {
        bol.classList.toggle('active');
        players.splice(players.indexOf(device),1)
        console.log(players)
      } else {
        bol.classList.add('active');
        players.push(device)
        console.log(players)
      }
    });
  });
}


const Search = function(){
  document.querySelector('.js-search').addEventListener('click' , function(){
    socketio.emit('start');
    document.querySelector('main').innerHTML = '<div><h2>Selecteer je spelers</h2><div class="bollen js-bollen"><p>Efkes geduld de devices worden ingeladen ....</p></div><button class="js-search">Search</button><br><button class="js-start">Start</button></div>'
    Search();
    Start();
  })
}
const Stop = function(){ 
  const stopbutton = document.querySelector('.js-stop');
  stopbutton.addEventListener('click', function(){
    socketio.emit('BF2_Stop');
    players = []
    document.querySelector('main').innerHTML = '<div><h2>Selecteer je spelers</h2><div class="bollen js-bollen"><p>Efkes geduld de devices worden ingeladen ....</p></div><button class="js-search">Search</button><br><button class="js-start">Start</button></div>'
    socketio.emit('start');
    Search();
    Start();
  });
}
const Start = function(){
  document.querySelector('.js-start').addEventListener('click' , function(){
  const pagina = document.querySelector('main')
  pagina.innerHTML = '<div class="bollen js-bollen"></div> <button class="js-stop">Stop</button>'
  Stop();
  const bollen = document.querySelector('.js-bollen');
  let bol = '';
  for(const key in players ){
    bol += `<div class="bol js-bol normal" data-device="${players[key]}"> <h2><span>300 BPM</span></h2> </div>`
  }
  bollen.innerHTML = bol
  socketio.emit('BF2_Playing_Devices', {"players":players});
  console.log("sended")
  })

}

const init = () => {
    console.log('Hartslag.js loaded V2');
    Search();
}

document.addEventListener('DOMContentLoaded', init);