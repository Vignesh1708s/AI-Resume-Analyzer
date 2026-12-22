
async function uploadResume() {

    const file = document.getElementById("resumeFile").files[0];

    if (!file) {
        alert("Please select a resume!");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {

        const response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        // Read backend response
        const data = await response.json();

        // Check backend errors
        if (!response.ok || data.error) {
            console.error("Backend Error:", data.error);
            alert(data.error || "Resume analysis failed!");
            return;
        }

        // Display personal details
        document.getElementById("name").innerText =
            data.name || "Not Found";

        document.getElementById("email").innerText =
            data.email || "Not Found";

        document.getElementById("phone").innerText =
            data.phone || "Not Found";

        // Display result section
        document.getElementById("result").style.display = "block";

        // Display score
        document.getElementById("score").innerText =
            data.score + "%";

        document.getElementById("strength").innerText =
            data.strength;

        document.getElementById("progress-bar").style.width =
            data.score + "%";

        // Display detected skills
        document.getElementById("skills").innerHTML =
            (data.skills || []).map(skill =>
                `<li>${skill}</li>`
            ).join("");

        // Display missing skills
        document.getElementById("missingSkills").innerHTML =
            (data.missing_skills || []).map(skill =>
                `<li>${skill}</li>`
            ).join("");

        // Display recommended jobs
        document.getElementById("jobs").innerHTML =
            (data.jobs || []).map(job =>
                `<li>${job}</li>`
            ).join("");

        // Display feedback
        document.getElementById("feedback").innerHTML =
            (data.feedback || []).map(item =>
                `<li>${item}</li>`
            ).join("");

        console.log("Resume Analysis Successful!", data);

    } catch (error) {

        console.error("Connection Error:", error);

        alert("Unable to communicate with Flask backend. Check your server.");
    }
}
