async function startCase() {
    const topic = document.getElementById("topic").value;

    document.getElementById("plaintiff").innerText = "Arguing...";
    document.getElementById("defendant").innerText = "Arguing...";
    document.getElementById("judge").innerText = "Judging...";

    const res = await fetch("http://127.0.0.1:8000/courtroom", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({topic: topic})
    });

    const data = await res.json();

    document.getElementById("plaintiff").innerText = data.plaintiff;
    document.getElementById("defendant").innerText = data.defendant;
    document.getElementById("judge").innerText = data.judge;
}