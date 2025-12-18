let watchId = null;
let route = [];
let map, polyline;

function startTracking() {
    if (!navigator.geolocation) {
        alert("Geolocation is not supported by your browser.");
        return;
    }

    route = [];
    map = L.map('map').setView([0, 0], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
    polyline = L.polyline([], { color: 'red' }).addTo(map);

    watchId = navigator.geolocation.watchPosition(pos => {
        const lat = pos.coords.latitude;
        const lng = pos.coords.longitude;
        route.push({ lat, lng });
        polyline.addLatLng([lat, lng]);
        map.setView([lat, lng], 16);
        document.getElementById('status').textContent = 'Tracking... Points: ${route.length}';
    }, err => {
        console.error(err);
    }, {
        enableHighAccuracy: true
    });
}

function stopTracking() {
    if (watchId !== null) {
        navigator.geolocation.clearWatch(watchId);
    }

    fetch('/save_route', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ route: routeData })
    })
    .then(res => res.json())
    .then(data => {
        console.log("Share URL:", data.share_url); 
        window.location.href = data.share_url;    
})
.catch(error => {
    console.error('Error:', error);
});
}