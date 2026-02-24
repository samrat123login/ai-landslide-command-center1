from flask import Flask, render_template_string
from flask_socketio import SocketIO
import random
import eventlet
import datetime

eventlet.monkey_patch()

app = Flask(__name__)
socketio = SocketIO(app)

# ----------------------------
# ADVANCED HTML TEMPLATE
# ----------------------------

html_template = """
<!DOCTYPE html>
<html>
<head>
<title>AI Landslide Command Center</title>

<script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>

<style>
body {
    margin:0;
    font-family: Arial;
    background:#0f172a;
    color:white;
}

.topbar {
    background:#1e293b;
    padding:15px;
    display:flex;
    justify-content:space-between;
}

.container {
    display:flex;
    height:90vh;
}

.panel {
    flex:1;
    padding:15px;
    overflow:auto;
}

.agent {
    padding:15px;
    margin:10px;
    border-radius:10px;
    text-align:center;
    transition:0.5s;
}

.normal { background:#14532d; }
.warning { background:#854d0e; }
.danger { background:#7f1d1d; }

button {
    padding:8px 15px;
    margin:5px;
    cursor:pointer;
}

#map {
    height:250px;
}

.log {
    border-bottom:1px solid gray;
    padding:5px;
}

.health-box {
    padding:10px;
    background:#1e293b;
    margin:5px;
    border-radius:8px;
}
</style>
</head>

<body>

<div class="topbar">
    <div>🛰 AI Landslide Command Center</div>
    <div>Status: <span id="globalStatus">NORMAL</span></div>
    <div>Time: <span id="clock"></span></div>
</div>

<div class="container">

<!-- LEFT PANEL -->
<div class="panel">
<h3>📊 Sensor Data (Node A)</h3>
<canvas id="chart1"></canvas>
<canvas id="chart2"></canvas>
<canvas id="chart3"></canvas>

<h3>🌍 Node Map</h3>
<div id="map"></div>
</div>

<!-- CENTER PANEL -->
<div class="panel">
<h3>🧠 Agentic AI</h3>
<div id="sentinel" class="agent normal">Sentinel Agent</div>
<div id="analyst" class="agent normal">Analyst Agent</div>
<div id="commander" class="agent normal">Commander Agent</div>

<h3>🔎 AI Reasoning</h3>
<div id="reasonBox"></div>

<h3>🎛 Simulation Controls</h3>
<button onclick="simulateWarning()">Trigger Warning</button>
<button onclick="simulateDanger()">Trigger Danger</button>
<button onclick="resetSystem()">Reset</button>
</div>

<!-- RIGHT PANEL -->
<div class="panel">
<h3>📡 Node Health</h3>
<div id="health"></div>

<h3>🗳 Mesh Voting</h3>
<div id="voting"></div>

<h3>🚨 Alerts</h3>
<div id="logs"></div>
</div>

</div>

<script>
var socket = io();

let labels=[];
let data1=[],data2=[],data3=[];

function createChart(id,label,color){
return new Chart(document.getElementById(id),{
type:'line',
data:{labels:labels,
datasets:[{label:label,data:[],borderColor:color,fill:false}]},
options:{animation:false}
});
}

let c1=createChart("chart1","Displacement","cyan");
let c2=createChart("chart2","Vibration","yellow");
let c3=createChart("chart3","Moisture","lime");

function updateAgents(status){
["sentinel","analyst","commander"].forEach(id=>{
document.getElementById(id).className="agent "+status.toLowerCase();
});
if(status==="DANGER"){
document.body.style.background="#3f0000";
setTimeout(()=>document.body.style.background="#0f172a",1000);
new Audio("https://actions.google.com/sounds/v1/alarms/alarm_clock.ogg").play();
}
}

socket.on("update",function(data){

if(labels.length>20){
labels.shift();
c1.data.datasets[0].data.shift();
c2.data.datasets[0].data.shift();
c3.data.datasets[0].data.shift();
}

labels.push("");
c1.data.datasets[0].data.push(data.displacement);
c2.data.datasets[0].data.push(data.vibration);
c3.data.datasets[0].data.push(data.moisture);

c1.update();c2.update();c3.update();

updateAgents(data.status);

document.getElementById("globalStatus").innerText=data.status;
document.getElementById("reasonBox").innerHTML=data.reason;
document.getElementById("health").innerHTML=data.health;
document.getElementById("voting").innerHTML=data.voting;

if(data.status!=="NORMAL"){
let log=document.createElement("div");
log.className="log";
log.innerHTML="<b>"+data.status+"</b> - "+data.reason;
document.getElementById("logs").prepend(log);
}
});

function simulateWarning(){socket.emit("simulate_warning");}
function simulateDanger(){socket.emit("simulate_danger");}
function resetSystem(){socket.emit("reset");}

setInterval(()=>{
document.getElementById("clock").innerText=new Date().toLocaleTimeString();
},1000);

// Leaflet Map
var map=L.map('map').setView([17.385,78.4867],8);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
L.marker([17.385,78.4867]).addTo(map).bindPopup("Node A");
L.marker([17.8,78.9]).addTo(map).bindPopup("Node B");
L.marker([17.2,78.1]).addTo(map).bindPopup("Node C");
</script>

</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(html_template)

def generate():
    while True:
        displacement=random.uniform(0,5)
        vibration=random.uniform(0,5)
        moisture=random.uniform(30,80)

        status="NORMAL"
        reason="Stable environmental conditions."
        voteA=voteB=voteC="NORMAL"

        if displacement>3 and vibration>3 and moisture>60:
            status="DANGER"
            reason="High displacement + sustained vibration + saturated soil."
            voteA=voteB="DANGER"
        elif displacement>2 or vibration>2:
            status="WARNING"
            reason="Moderate anomaly detected."
            voteA="WARNING"

        voting=f"Node A: {voteA}<br>Node B: {voteB}<br>Node C: {voteC}<br><b>Final: {status}</b>"

        health=f"""
        <div class='health-box'>CPU Load: {random.randint(10,40)}%</div>
        <div class='health-box'>Battery: {random.randint(60,100)}%</div>
        <div class='health-box'>LoRa: Connected</div>
        """

        socketio.emit("update",{
            "displacement":round(displacement,2),
            "vibration":round(vibration,2),
            "moisture":round(moisture,2),
            "status":status,
            "reason":reason,
            "voting":voting,
            "health":health
        })

        socketio.sleep(1)

@socketio.on("simulate_warning")
def warn():
    socketio.emit("update",{
        "displacement":3,
        "vibration":3,
        "moisture":50,
        "status":"WARNING",
        "reason":"Simulated Warning Event",
        "voting":"Manual Override",
        "health":"Manual Mode"
    })

@socketio.on("simulate_danger")
def danger():
    socketio.emit("update",{
        "displacement":5,
        "vibration":5,
        "moisture":80,
        "status":"DANGER",
        "reason":"Simulated Landslide Event",
        "voting":"Manual Override",
        "health":"Manual Mode"
    })

@socketio.on("reset")
def reset():
    socketio.emit("update",{
        "displacement":0,
        "vibration":0,
        "moisture":30,
        "status":"NORMAL",
        "reason":"System Reset",
        "voting":"All Normal",
        "health":"System Stable"
    })

if __name__=="__main__":
    socketio.start_background_task(generate)
    socketio.run(app, host="127.0.0.1", port=8000, debug=True)