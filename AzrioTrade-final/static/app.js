function updateDashboard() {

    window.location.reload();

}



function startAI() {

    fetch("/start", {

        method: "POST"

    })

    .then(response => response.json())

    .then(data => {

        alert(data.message);

    })

    .catch(error => {

        alert("Ошибка запуска AI");

    });

}



function stopAI() {

    fetch("/stop", {

        method: "POST"

    })

    .then(response => response.json())

    .then(data => {

        alert(data.message);

    })

    .catch(error => {

        alert("Ошибка остановки AI");

    });

}