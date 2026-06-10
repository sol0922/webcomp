const SIGNUP_API_URL = "http://127.0.0.1:8000/api/students/register";

document.getElementById("signupForm").addEventListener("submit", async (event) => {
    event.preventDefault(); // Stop page from refreshing

    const name = document.getElementById("studentName").value;
    const email = document.getElementById("studentEmail").value;
    const course = document.getElementById("courseSelect").value;
    const feedback = document.getElementById("formFeedback");

    // Clear previous feedback styles
    feedback.className = "feedback-message";
    feedback.textContent = "Processing registration...";

    try {
        // Send data to the Python backend
        const response = await fetch(SIGNUP_API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name: name, email: email, enrolled_course: course })
        });

        const result = await response.json();

        if (response.ok) {
            feedback.classList.add("success");
            feedback.textContent = `Success! ${result.message}`;
            document.getElementById("signupForm").reset(); // Clear the form
        } else {
            feedback.classList.add("error");
            feedback.textContent = result.detail || "Registration failed.";
        }
    } catch (error) {
        console.error("Error submitting form:", error);
        feedback.classList.add("error");
        feedback.textContent = "Server connection timed out. Is your Python backend running?";
    }
});