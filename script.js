function analyze() {
    let symptom = document.getElementById("symptom").value;

    // call backend running on port 5001
    fetch("http://127.0.0.1:5001/predict", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ symptom: symptom })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            document.getElementById("result").innerHTML = `<p style='color:red;'>Error: ${data.error}</p>`;
            return;
        }

        document.getElementById("result").innerHTML = `
            <h3>Disease: ${data.disease}</h3>
            <p><b>Doctor:</b> ${data.doctor}</p>
            <p><b>Severity:</b> ${data.severity}</p>
            <p><b>Medicines:</b> ${(data.medicines || []).join(", ")}</p>
            <p><b>Natural Remedies:</b> ${(data.remedies || []).join(", ")}</p>
            ${data.emergency ? "<p style='color:red;'>🚨 Emergency! Visit hospital immediately</p>" : ""}
        `;
    })
    .catch(err => {
        document.getElementById("result").innerHTML = `<p style='color:red;'>Request failed: ${err.message}</p>`;
    });
}

function findHospital() {
    window.open("https://www.google.com/maps/search/nearest+hospital");
}
